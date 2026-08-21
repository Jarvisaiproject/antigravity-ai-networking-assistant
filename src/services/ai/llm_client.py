import json
import logging
import httpx
from typing import Optional, Dict, Any, List
from src.config import settings

logger = logging.getLogger(__name__)

class LLMClient:
    @classmethod
    async def generate_completion(
        cls,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 600
    ) -> Optional[str]:
        if settings.GEMINI_API_KEY and settings.GEMINI_API_KEY.strip():
            try:
                gemini_text = await cls._call_gemini(prompt, system_prompt, temperature)
                if gemini_text:
                    return gemini_text.strip()
            except Exception as e:
                logger.warning(f'Gemini API error: {e}')

        if settings.OPENAI_API_KEY and settings.OPENAI_API_KEY.strip():
            try:
                openai_text = await cls._call_openai(prompt, system_prompt, temperature, max_tokens)
                if openai_text:
                    return openai_text.strip()
            except Exception as e:
                logger.warning(f'OpenAI API error: {e}')

        return None

    @classmethod
    async def _call_gemini(cls, prompt: str, system_prompt: Optional[str], temperature: float) -> Optional[str]:
        url = f'https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={settings.GEMINI_API_KEY}'
        full_content = prompt
        if system_prompt:
            full_content = f'{system_prompt}\\n\\n{prompt}'

        payload = {
            'contents': [{
                'parts': [{'text': full_content}]
            }],
            'generationConfig': {
                'temperature': temperature,
                'maxOutputTokens': 800
            }
        }

        async with httpx.AsyncClient() as client:
            resp = await client.post(url, json=payload, timeout=20.0)
            if resp.status_code == 200:
                data = resp.json()
                candidates = data.get('candidates', [])
                if candidates:
                    parts = candidates[0].get('content', {}).get('parts', [])
                    if parts:
                        return parts[0].get('text', '')
        return None

    @classmethod
    async def _call_openai(cls, prompt: str, system_prompt: Optional[str], temperature: float, max_tokens: int) -> Optional[str]:
        url = 'https://api.openai.com/v1/chat/completions'
        messages = []
        if system_prompt:
            messages.append({'role': 'system', 'content': system_prompt})
        messages.append({'role': 'user', 'content': prompt})

        payload = {
            'model': 'gpt-4o-mini',
            'messages': messages,
            'temperature': temperature,
            'max_tokens': max_tokens
        }
        headers = {
            'Authorization': f'Bearer {settings.OPENAI_API_KEY}',
            'Content-Type': 'application/json'
        }

        async with httpx.AsyncClient() as client:
            resp = await client.post(url, json=payload, headers=headers, timeout=20.0)
            if resp.status_code == 200:
                data = resp.json()
                choices = data.get('choices', [])
                if choices:
                    return choices[0].get('message', {}).get('content', '')
        return None
