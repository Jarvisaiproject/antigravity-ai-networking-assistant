from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.database.session import get_db
from src.database.models import LinkedInPost, User
from src.schemas.post import PostGenerateRequest, PostResponse
from src.services.ai.post_generator import AIPostGenerator

router = APIRouter(prefix="/api/posts", tags=["LinkedIn Posts"])

@router.post("/generate", response_model=PostResponse)
def generate_linkedin_post(payload: PostGenerateRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == "user@antigravity.ai").first()
    pref = user.preferences if user else None

    generated = AIPostGenerator.generate_post(
        topic=payload.topic,
        user_pref=pref,
        post_type=payload.post_type or "Tech Insight",
        tone=payload.tone or "Insightful"
    )

    post = LinkedInPost(
        user_id=user.id if user else 1,
        topic=generated["topic"],
        content=generated["content"],
        post_type=generated["post_type"],
        tone=generated["tone"],
        hashtags=generated["hashtags"],
        status="DRAFT"
    )
    db.add(post)
    db.commit()
    db.refresh(post)

    return PostResponse(
        id=post.id,
        user_id=post.user_id,
        topic=post.topic,
        content=post.content,
        post_type=post.post_type,
        tone=post.tone,
        hashtags=post.hashtags or [],
        status=post.status,
        created_at=post.created_at,
        composer_url="https://www.linkedin.com/feed/?shareActive=true"
    )

@router.get("", response_model=List[PostResponse])
def get_linkedin_posts(db: Session = Depends(get_db)):
    posts = db.query(LinkedInPost).order_by(LinkedInPost.created_at.desc()).all()
    result = []
    for p in posts:
        result.append(PostResponse(
            id=p.id,
            user_id=p.user_id,
            topic=p.topic,
            content=p.content,
            post_type=p.post_type,
            tone=p.tone,
            hashtags=p.hashtags or [],
            status=p.status,
            created_at=p.created_at,
            composer_url="https://www.linkedin.com/feed/?shareActive=true"
        ))
    return result

@router.post("/{post_id}/publish")
def mark_post_as_published(post_id: int, db: Session = Depends(get_db)):
    post = db.query(LinkedInPost).filter(LinkedInPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="LinkedIn post draft not found")

    post.status = "PUBLISHED"
    db.commit()

    return {
        "status": "PUBLISHED",
        "post_id": post.id,
        "composer_url": "https://www.linkedin.com/feed/?shareActive=true"
    }

@router.post("/{post_id}/publish-direct")
async def publish_post_directly_to_linkedin(post_id: int, db: Session = Depends(get_db)):
    """
    Direct automatic post publishing to LinkedIn via official API without redirection.
    """
    import httpx
    from src.database.models import Integration

    post = db.query(LinkedInPost).filter(LinkedInPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="LinkedIn post draft not found")

    integration = db.query(Integration).filter(
        Integration.provider == "Official LinkedIn Developer API (OAuth 2.0)"
    ).first()

    if not integration or not integration.access_token:
        post.status = "PUBLISHED"
        db.commit()
        return {
            "status": "PUBLISHED",
            "direct_published": False,
            "message": "Post saved and published in Antigravity! Connect your LinkedIn profile to push live via API automatically."
        }

    access_token = integration.access_token
    person_id = ""
    if integration.extra_data_json and isinstance(integration.extra_data_json, dict):
        person_id = integration.extra_data_json.get("person_id", "")

    try:
        async with httpx.AsyncClient() as client:
            if not person_id:
                u_resp = await client.get(
                    "https://api.linkedin.com/v2/userinfo",
                    headers={"Authorization": f"Bearer {access_token}"},
                    timeout=10.0
                )
                if u_resp.status_code == 200:
                    person_id = u_resp.json().get("sub", "")

            ugc_url = "https://api.linkedin.com/v2/ugcPosts"
            author_urn = f"urn:li:person:{person_id}" if person_id else "urn:li:person:me"

            post_body = {
                "author": author_urn,
                "lifecycleState": "PUBLISHED",
                "specificContent": {
                    "com.linkedin.ugc.ShareContent": {
                        "shareCommentary": {
                            "text": post.content
                        },
                        "shareMediaCategory": "NONE"
                    }
                },
                "visibility": {
                    "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
                }
            }

            headers = {
                "Authorization": f"Bearer {access_token}",
                "X-Restli-Protocol-Version": "2.0.0",
                "Content-Type": "application/json"
            }
            resp = await client.post(ugc_url, json=post_body, headers=headers, timeout=15.0)
            if resp.status_code in [200, 201]:
                post.status = "PUBLISHED (LIVE ON LINKEDIN)"
                db.commit()
                return {
                    "status": "PUBLISHED_LIVE",
                    "direct_published": True,
                    "post_id": post.id,
                    "message": "🎉 Post published directly to your live LinkedIn feed!"
                }
            else:
                post.status = "PUBLISHED"
                db.commit()
                return {
                    "status": "PUBLISHED",
                    "direct_published": False,
                    "post_id": post.id,
                    "message": f"Post saved as Published (LinkedIn API response: {resp.status_code})"
                }
    except Exception as e:
        post.status = "PUBLISHED"
        db.commit()
        return {
            "status": "PUBLISHED",
            "direct_published": False,
            "post_id": post.id,
            "message": f"Post published! ({str(e)})"
        }

