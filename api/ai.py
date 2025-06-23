from fastapi import APIRouter, HTTPException
import httpx
import os

router = APIRouter()

TOGETHER_API_KEY = os.getenv("TOGETHER_API_KEY", "399ea4863b0ef6dc3ebe14b7753dffcaf9883fd32d3a2afd5330551ae2388861")
TOGETHER_API_URL = "https://api.together.xyz/v1/completions"

HEADERS = {
    "Authorization": f"Bearer {TOGETHER_API_KEY}",
    "Content-Type": "application/json",
}


@router.post("/generate-suggestions")
async def generate_suggestions(prompt: str):
    """
    Improves a resume line using Together.ai (Mistral-7B)
    """
    if not prompt or len(prompt.strip()) < 10:
        raise HTTPException(status_code=400, detail="Prompt too short or empty.")

    payload = {
        "model": "mistralai/Mistral-7B-Instruct-v0.1",
        "prompt": f"Improve the following resume line:\n{prompt}",
        "max_tokens": 200,
        "temperature": 0.7,
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(TOGETHER_API_URL, headers=HEADERS, json=payload)

    if response.status_code != 200:
        raise HTTPException(status_code=500, detail="AI suggestion failed")

    result = response.json()
    return {
        "input": prompt,
        "suggestion": result["choices"][0]["text"].strip()
    }


@router.post("/generate-cover-letter")
async def generate_cover_letter(prompt: str):
    """
    Generates a cover letter using Together.ai (Mistral-7B)
    """
    if not prompt or len(prompt.strip()) < 10:
        raise HTTPException(status_code=400, detail="Prompt too short or empty.")

    payload = {
        "model": "mistralai/Mistral-7B-Instruct-v0.1",
        "prompt": f"Write a professional cover letter based on the following information:\n{prompt}",
        "max_tokens": 500,
        "temperature": 0.7,
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(TOGETHER_API_URL, headers=HEADERS, json=payload)

    if response.status_code != 200:
        raise HTTPException(status_code=500, detail="AI cover letter generation failed")

    result = response.json()
    return {
        "input": prompt,
        "cover_letter": result["choices"][0]["text"].strip()
    }
