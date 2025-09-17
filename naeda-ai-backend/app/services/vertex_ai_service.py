import os
import asyncio
import vertexai
from vertexai.generative_models import GenerativeModel, GenerationConfig

# Per the user's instruction, authentication is handled automatically in a GCP environment
# or via the GOOGLE_APPLICATION_CREDENTIALS environment variable.
# We initialize the Vertex AI client here. Project and location can be set via env vars.
PROJECT_ID = os.environ.get("GCP_PROJECT_ID")
# Defaulting location to asia-northeast3 based on the user's console link.
LOCATION = os.environ.get("GCP_LOCATION", "asia-northeast3")

vertexai.init(project=PROJECT_ID, location=LOCATION)

async def generate_chat_response(system_prompt: str, memory_context: str, user_message: str) -> str:
    """
    Generates a chat response using the Vertex AI Gemini model by combining
    the system prompt, recent memories, and the user's message.
    """
    # Per the user's example, the system prompt is used for system_instruction,
    # and the full context is passed to generate_content.
    full_prompt = f"{system_prompt}\n\n{memory_context}\n\n{user_message}"

    model = GenerativeModel(
        "gemini-1.0-pro",
        system_instruction=system_prompt
    )

    generation_config = GenerationConfig(
        temperature=0.8,
        max_output_tokens=1024,
    )

    # The generate_content method is synchronous. To avoid blocking the async
    # event loop of FastAPI, we run it in a separate thread.
    response = await asyncio.to_thread(
        model.generate_content,
        contents=full_prompt,
        generation_config=generation_config
    )

    return response.text
