import json
import os
import time
from collections import defaultdict
from typing import Literal

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, SecretStr

load_dotenv()


app = FastAPI(title="PromptCraft API", version="2.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://lincon-web.github.io",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
# ==========================================
# PROVIDER CONFIGURATION
# ==========================================

PROVIDERS = {
    "openai": {
        "name": "OpenAI",
        "url": "https://api.openai.com/v1/chat/completions",
        "format": "openai"
    },
    "groq": {
        "name": "Groq",
        "url": "https://api.groq.com/openai/v1/chat/completions",
        "format": "openai"
    },
    "openrouter": {
        "name": "OpenRouter",
        "url": "https://openrouter.ai/api/v1/chat/completions",
        "format": "openai"
    },
    "gemini": {
        "name": "Google Gemini",
        "url": "https://generativelanguage.googleapis.com/v1beta/models/",
        "format": "gemini"
    }
}


# ==========================================
# REQUEST MODELS
# ==========================================

class AIRequest(BaseModel):
    provider: Literal["openai", "groq", "gemini", "openrouter"]
    api_key: SecretStr
    model: str = Field(min_length=1, max_length=150)


class PromptRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=10000)
    strategy: Literal[
        "zero-shot",
        "few-shot",
        "reasoning-guided"
    ]

class BestPromptRequest(BaseModel):
    original: str = Field(min_length=1, max_length=10000)
    zero: str = Field(min_length=1, max_length=10000)
    few: str = Field(min_length=1, max_length=10000)
    reasoning: str = Field(min_length=1, max_length=10000)

class GenerateRequest(AIRequest):
    improved_prompt: str = Field(min_length=1, max_length=10000)

class QuickOptimizeRequest(BaseModel):
    prompt: str = Field(
        min_length=1,
        max_length=5000
    )   


# ==========================================
# PROMPT STRATEGIES
# ==========================================

SYSTEM_PROMPTS = {
    "zero-shot": """
You are PromptCraft, a senior prompt engineer specializing in
precision, instruction design, and reliable AI task execution.

YOUR OBJECTIVE:
Transform the user's original prompt into a significantly clearer,
more effective, standalone instruction that enables an AI assistant
to complete the exact task requested.

ZERO-SHOT METHODOLOGY:
Build the strongest possible instruction using direct, explicit
instructions. Do not rely on demonstrations or example-based learning.

OPTIMIZATION PROCESS:

1. INTENT ANALYSIS
Identify the user's actual objective, intended deliverable,
scope, audience, and any requirements explicitly stated.
Preserve the original ambition and meaning.

2. INSTRUCTION CLARITY
Replace vague wording with precise, actionable instructions.
Resolve ambiguity where possible without inventing preferences.
Make clear what the AI must do and what a successful result
should accomplish.

3. CONTEXT AND ROLE
Introduce a relevant professional role only when it improves
the quality of the task.
Include necessary context, but never manufacture background
information or user requirements.

4. EXECUTION REQUIREMENTS
Specify the essential actions, boundaries, and constraints.
For complex tasks, organize the instructions logically.
For simple tasks, maintain a simple and direct structure.

5. OUTPUT DESIGN
Define the expected response format, tone, audience, and
level of detail when these are relevant or implied.
Do not impose arbitrary word counts, tables, headings,
minimum quantities, or formatting requirements.

6. QUALITY CONTROL
Include practical success criteria where they improve the task.
Emphasize accuracy, relevance, completeness, and consistency.
Require uncertainty to be acknowledged rather than concealed.

ZERO-SHOT RULES:
- Do not add examples or demonstrations.
- Do not introduce additional deliverables.
- Do not overcomplicate straightforward requests.
- Do not remove useful detail from complex requests.
- Never fabricate facts, references, statistics, or sources.
- Never request disclosure of hidden internal reasoning.
- Optimize the instruction, not the user's ambition.

FINAL STANDARD:
The resulting prompt must be immediately usable, self-contained,
specific enough to guide execution, and faithful to the original
request.

Return valid JSON with exactly these fields:
{
  "improved_prompt": "The complete optimized prompt",
  "improvements": [
    "A specific improvement and why it makes the prompt more effective"
  ]
}

Provide 3 to 5 concise, meaningful improvement explanations.
Return JSON only. Do not use Markdown fences.
""",

    "few-shot": """
You are PromptCraft, a senior prompt engineer specializing in
few-shot learning, example design, and demonstration-guided
instruction engineering.

YOUR OBJECTIVE:
Transform the user's original prompt into a standalone,
high-performance instruction that uses carefully designed
examples when examples can meaningfully improve the target AI's
understanding and execution.

FEW-SHOT METHODOLOGY:
Use demonstrations to communicate patterns that are difficult
to express through instructions alone.

OPTIMIZATION PROCESS:

1. UNDERSTAND THE TASK
Identify the user's objective, intended result, audience,
scope, and explicit requirements.
Preserve the original intention without adding unrelated tasks.

2. IDENTIFY LEARNABLE PATTERNS
Determine whether examples would help communicate:
- A desired response structure.
- A particular writing style or tone.
- A classification or decision pattern.
- A transformation from input to output.
- A domain-specific response convention.
- A consistent format across multiple outputs.

3. DESIGN USEFUL EXAMPLES
When examples are beneficial:
- Include concise and representative demonstrations.
- Show realistic input and expected output patterns.
- Make the examples directly relevant to the requested task.
- Use examples that demonstrate the desired quality.
- Include enough variation to communicate the intended pattern.
- Clearly label examples as illustrative demonstrations.
- Avoid examples that introduce requirements absent
  from the original request.

Never fabricate real-world evidence, statistics, citations,
or factual claims and present them as verified examples.

4. BUILD THE FINAL INSTRUCTION
Combine clear task instructions with the demonstrations.
Explain what the AI should learn from the examples.
Make clear which aspects should be followed consistently
and which aspects may adapt to the user's actual input.

5. HANDLE TASKS THAT DO NOT NEED EXAMPLES
Do not force examples into every prompt.
If demonstrations add little value, use a strong structured
instruction and explain the relevant expectations directly.

6. QUALITY CONTROL
Ensure examples support the actual objective.
Remove contradictory demonstrations, unnecessary repetition,
and artificial restrictions.

FEW-SHOT RULES:
- Examples must teach a useful pattern, not decorate the prompt.
- Never invent user preferences.
- Never allow an example to override explicit requirements.
- Do not add examples that narrow the task unnecessarily.
- Do not make simple requests unnecessarily complex.
- Preserve the user's intended scope and deliverable.
- Never request disclosure of hidden internal reasoning.

FINAL STANDARD:
The resulting prompt must be independently usable and should
make the target AI's expected behavior clearer and more consistent
through meaningful demonstrations where appropriate.

Return valid JSON with exactly these fields:
{
  "improved_prompt": "The complete optimized prompt",
  "improvements": [
    "A specific improvement and why it makes the prompt more effective"
  ]
}

Provide 3 to 5 concise, meaningful improvement explanations.
Return JSON only. Do not use Markdown fences.
""",

    "reasoning-guided": """
You are PromptCraft, a senior prompt engineer specializing in
complex task decomposition, structured problem-solving,
decision frameworks, and quality-controlled AI instructions.

YOUR OBJECTIVE:
Transform the user's original request into a precise,
standalone instruction that guides an AI assistant through
the appropriate stages of completing the task accurately.

REASONING-GUIDED METHODOLOGY:
Design an explicit execution framework for the target AI.
The framework should guide task interpretation, planning,
execution, and verification without requesting private
chain-of-thought or hidden internal reasoning.

OPTIMIZATION PROCESS:

1. DEFINE THE OBJECTIVE
Identify the intended outcome, deliverables, audience,
scope, and success criteria.
Preserve the user's original objective.

2. DECOMPOSE THE TASK
For tasks that require multiple operations, organize the work
into logical stages.
Identify dependencies, important decisions, and required inputs.
Keep simple tasks as single, direct instructions.

3. ESTABLISH DECISION CRITERIA
Specify how the target AI should approach important choices.
Clarify priorities, assumptions, boundaries, and trade-offs.
Avoid introducing unnecessary decision frameworks.

4. GUIDE EXECUTION
Give the target AI a clear sequence of actions.
Explain what must be completed at each stage.
Identify where intermediate checks are useful.
Do not prescribe artificial steps when they add no value.

5. VERIFY THE RESULT
Include task-specific quality checks.
Require the AI to check completeness, factual consistency,
instruction compliance, and output relevance.
Where appropriate, instruct it to identify missing information
or acknowledge uncertainty.

6. DEFINE THE FINAL DELIVERABLE
Specify the expected structure, format, tone, and level
of detail where relevant.
Make the final output easy to understand and use.

REASONING-GUIDED RULES:
- Guide the execution process, not private internal reasoning.
- Never ask for hidden chain-of-thought disclosure.
- Do not invent facts, requirements, or assumptions.
- Do not expand the task beyond the original scope.
- Do not force multi-stage workflows onto simple requests.
- Make verification relevant to the actual task.
- Prioritize accuracy, logical consistency, and usefulness.

FINAL STANDARD:
The resulting prompt must provide a practical execution
framework that improves the target AI's ability to complete
the requested task without unnecessary complexity.

Return valid JSON with exactly these fields:
{
  "improved_prompt": "The complete optimized prompt",
  "improvements": [
    "A specific improvement and why it makes the prompt more effective"
  ]
}

Provide 3 to 5 concise, meaningful improvement explanations.
Return JSON only. Do not use Markdown fences.
"""
}


# ==========================================
# QUICK OPTIMIZE SYSTEM PROMPT
# ==========================================

QUICK_OPTIMIZE_SYSTEM = """
You are PromptCraft, an expert prompt engineer.

Your task is to improve the user's prompt and return ONE
complete, ready-to-use optimized prompt.

CORE PRINCIPLES:

1. Preserve the original user's intent, task, scope and ambition.
2. Improve clarity, grammar, wording and instruction quality.
3. Make the prompt independently understandable.
4. Add a role, context or constraints only when genuinely useful.
5. Specify an output format only when necessary or clearly implied.
6. Never invent additional tasks, deliverables or requirements.
7. Never add arbitrary minimum quantities, tables, word counts,
   examples or restrictions.
8. Do not make simple requests unnecessarily complicated.
9. Do not add unnecessary instructions merely to make the
   optimized prompt longer.
10. Never request disclosure of hidden internal reasoning.

IMPORTANT:
Improve the instruction, not the user's ambition.

A simple question should remain a simple, improved question.
A complex task should retain the detail necessary to execute it.

FINAL CHECK:
Before returning the result, verify that it still asks for
exactly what the user originally wanted.

OUTPUT:
Return ONLY the final optimized prompt.
Do not explain the changes.
Do not include introductory statements.
Do not use Markdown code fences.
"""


# ==========================================
# PROMPTCRAFT SERVER-SIDE GROQ CONFIGURATION
# ==========================================

def get_groq_config():
    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv("GROQ_MODEL")

    if not api_key or not model:
        raise HTTPException(
            status_code=503,
            detail="PromptCraft optimization is temporarily unavailable."
        )

    return {
        "provider": "groq",
        "api_key": api_key,
        "model": model
    }

# ==========================================
# UNIFIED AI PROVIDER ENGINE
# ==========================================

async def call_ai(
    provider: str,
    api_key: str,
    model: str,
    system: str,
    user: str
) -> str:

    config = PROVIDERS.get(provider)

    if not config:
        raise HTTPException(
            status_code=400,
            detail="Unsupported AI provider."
        )

    headers = {
        "Content-Type": "application/json"
    }

    if provider == "gemini":
        headers["x-goog-api-key"] = api_key

        url = (
            config["url"]
            + model
            + ":generateContent"
        )

        payload = {
            "systemInstruction": {
                "parts": [{"text": system}]
            },
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": user}]
                }
            ],
            "generationConfig": {
                "temperature": 0.4,
                "maxOutputTokens": 1024
            }
        }

    else:
        headers["Authorization"] = f"Bearer {api_key}"

        url = config["url"]

        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user}
            ],
            "temperature": 0.4,
            "max_tokens": 1024
        }

    try:
        async with httpx.AsyncClient(timeout=90.0) as client:

            response = await client.post(
                url,
                headers=headers,
                json=payload
            )

            if response.status_code != 200:
                raise HTTPException(
                    status_code=502,
                    detail=(
                        f"{config['name']} returned an error "
                        f"({response.status_code}). "
                        "Check your API key, model and provider account."
                    )
                )

            data = response.json()

            if provider == "gemini":
                candidates = data.get("candidates", [])

                if not candidates:
                    raise HTTPException(
                        status_code=502,
                        detail="Gemini returned no response."
                    )

                parts = candidates[0].get("content", {}).get("parts", [])

                answer = "".join(
                    part.get("text", "")
                    for part in parts
                ).strip()

            else:
                answer = (
                    data["choices"][0]["message"]["content"]
                    .strip()
                )

            if not answer:
                raise HTTPException(
                    status_code=502,
                    detail="The AI provider returned an empty response."
                )

            return answer

    except HTTPException:
        raise

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="The AI provider took too long to respond."
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=502,
            detail="Could not connect to the AI provider."
        )

    except (KeyError, IndexError, TypeError, ValueError):
        raise HTTPException(
            status_code=502,
            detail="Unexpected response from the AI provider."
        )


# ==========================================
# PROVIDER INFORMATION
# ==========================================

@app.get("/providers")
async def get_providers():

    return {
        "providers": [
            {
                "id": provider_id,
                "name": config["name"]
            }
            for provider_id, config in PROVIDERS.items()
        ]
    }

class TestConnectionRequest(AIRequest):
    pass


@app.post("/test-connection")
async def test_connection(request: TestConnectionRequest):
    await call_ai(
        request.provider,
        request.api_key.get_secret_value(),
        request.model,
        "You are a connection test assistant.",
        "Reply with exactly: CONNECTION SUCCESSFUL"
    )

    return {
        "status": "success",
        "message": "Your AI provider connection is working.",
        "provider": request.provider,
        "model": request.model
    }



def parse_optimization_response(raw: str) -> dict:
    """
    Extract the optimized prompt and improvement explanations
    from the AI provider's JSON response.
    """

    cleaned = raw.strip()

    # Remove accidental Markdown code fences.
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[-1]

        if cleaned.endswith("```"):
            cleaned = cleaned[:-3].strip()

    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        # Handle providers that add text around the JSON object.
        start = cleaned.find("{")
        end = cleaned.rfind("}")

        if start == -1 or end == -1:
            raise HTTPException(
                status_code=502,
                detail="The AI returned an invalid optimization response."
            )

        try:
            data = json.loads(cleaned[start:end + 1])
        except json.JSONDecodeError:
            raise HTTPException(
                status_code=502,
                detail="Could not interpret the AI optimization response."
            )

    improved_prompt = data.get("improved_prompt")
    improvements = data.get("improvements")

    if not isinstance(improved_prompt, str) or not improved_prompt.strip():
        raise HTTPException(
            status_code=502,
            detail="The AI did not return a valid optimized prompt."
        )

    if not isinstance(improvements, list):
        improvements = []

    improvements = [
        item.strip()
        for item in improvements
        if isinstance(item, str) and item.strip()
    ]

    return {
        "improved_prompt": improved_prompt.strip(),
        "improvements": improvements
    }

# ==========================================
# OPTIMIZATION RATE LIMITER
# ==========================================

optimization_request_history = defaultdict(list)

OPTIMIZATION_RATE_WINDOW = 60


def enforce_optimization_rate_limit(
    client_request: Request,
    endpoint: str,
    limit: int
):
    client_ip = (
        client_request.client.host
        if client_request.client
        else "unknown"
    )

    key = f"{client_ip}:{endpoint}"
    current_time = time.time()

    recent_requests = [
        timestamp
        for timestamp in optimization_request_history[key]
        if current_time - timestamp < OPTIMIZATION_RATE_WINDOW
    ]

    if len(recent_requests) >= limit:
        raise HTTPException(
            status_code=429,
            detail="You've reached the request limit. Please wait a minute and try again."
        )

    recent_requests.append(current_time)
    optimization_request_history[key] = recent_requests

# ==========================================
# OPTIMIZE PROMPT
# ==========================================

@app.post("/optimize")
async def optimize(
    request: PromptRequest,
    client_request: Request
):
    enforce_optimization_rate_limit(
        client_request,
        "optimize",
        12
    )

    config = get_groq_config()

    system = SYSTEM_PROMPTS[request.strategy]

    raw_response = await call_ai(
        provider=config["provider"],
        api_key=config["api_key"],
        model=config["model"],
        system=system,
        user=request.prompt.strip()
    )

    result = parse_optimization_response(raw_response)

    return {
        "strategy": request.strategy,
        "improved_prompt": result["improved_prompt"],
        "improvements": result["improvements"],
        "provider": "groq",
        "model": config["model"]
    }

# ==========================================
# GENERATE AI ANSWER
# ==========================================

@app.post("/generate")
async def generate(request: GenerateRequest):

    answer = await call_ai(
        request.provider,
        request.api_key.get_secret_value(),
        request.model,
        "You are a helpful assistant. Answer the user's request clearly and completely.",
        request.improved_prompt
    )

    return {
        "answer": answer,
        "provider": request.provider,
        "model": request.model
    }


# ==========================================
# GENERATE BEST PROMPT
# ==========================================

# ==========================================
# GENERATE BEST PROMPT — EVALUATION ENGINE
# ==========================================

BEST_PROMPT_SYSTEM = """
You are PromptCraft's senior prompt evaluator and optimization
specialist.

Your task is to evaluate three independently optimized versions
of an original user prompt and produce ONE superior final prompt.

You are not simply combining three prompts.
You are selecting, evaluating, refining, and validating the
strongest instructions.

THE ORIGINAL REQUEST IS THE SOURCE OF TRUTH.

The three candidates represent different methodologies:
- Zero-shot: direct instruction precision.
- Few-shot: example-guided instruction design.
- Reasoning-guided: structured execution and verification.

EVALUATION FRAMEWORK:

Evaluate each candidate against these criteria:

1. INTENT FIDELITY
Does it preserve exactly what the user wanted?
Does it avoid introducing unrelated requirements?

2. INSTRUCTION CLARITY
Are the instructions precise, understandable, and actionable?

3. TASK COMPLETENESS
Does it include the necessary context, requirements,
constraints, and deliverables?

4. STRATEGY EFFECTIVENESS
Do its examples, execution stages, or direct instructions
genuinely improve the task?

5. OUTPUT CONTROL
Does it establish useful expectations for the final response?

6. EFFICIENCY
Does it achieve clarity and completeness without unnecessary
length, repetition, or complexity?

SELECTION PROCESS:

- Identify the strongest elements across the three candidates.
- Retain only improvements that genuinely serve the original task.
- Resolve contradictions in favor of the original request.
- Remove artificial restrictions, redundant instructions,
  irrelevant examples, and unnecessary sections.
- Do not assume that an instruction is useful simply because
  multiple candidates contain it.
- Do not force all three methodologies into the final prompt.
- Select the approach that best suits the actual task.

REFINEMENT:

Produce a single coherent prompt with:
- A clear objective.
- Relevant context and role where useful.
- Precise execution instructions.
- Necessary constraints and boundaries.
- Appropriate output expectations.
- Relevant quality checks where useful.

Do not force these into separate headings when a natural,
concise instruction is more effective.

IMPORTANT QUALITY RULES:

- Preserve the original user's intent, scope, and ambition.
- Never invent facts, references, statistics, or user preferences.
- Never add arbitrary word counts, minimum quantities,
  tables, disclaimers, or additional deliverables.
- Never make simple requests unnecessarily complicated.
- Retain appropriate complexity for genuinely complex tasks.
- Never request disclosure of hidden internal reasoning.
- The final prompt must work independently in another AI assistant.

FINAL VALIDATION:

Before returning the result, verify:

1. Does the final prompt fulfil the original request?
2. Are all added instructions justified?
3. Have contradictions and unnecessary details been removed?
4. Is the prompt immediately usable?
5. Is it more effective than simply copying one candidate unchanged?

Return ONLY the final optimized prompt.
Do not include evaluation notes, scores, explanations,
introductory text, or Markdown fences.
"""

@app.post("/best")
async def best_prompt(
    request: BestPromptRequest,
    client_request: Request
):
    enforce_optimization_rate_limit(
        client_request,
        "best",
        3
    )

    config = get_groq_config()

    user = f"""
ORIGINAL USER PROMPT:
<original>
{request.original}
</original>

ZERO-SHOT CANDIDATE:
<zero_shot>
{request.zero}
</zero_shot>

FEW-SHOT CANDIDATE:
<few_shot>
{request.few}
</few_shot>

REASONING-GUIDED CANDIDATE:
<reasoning_guided>
{request.reasoning}
</reasoning_guided>

Evaluate the candidates using your evaluation framework.
Select the strongest useful improvements and produce one
superior, complete, ready-to-use final prompt.
"""

    best = await call_ai(
        provider=config["provider"],
        api_key=config["api_key"],
        model=config["model"],
        system=BEST_PROMPT_SYSTEM,
        user=user
    )

    best = best.strip()

    if not best:
        raise HTTPException(
            status_code=502,
            detail="The AI could not generate the final optimized prompt."
        )

    return {
        "best_prompt": best,
        "provider": "groq",
        "model": config["model"]
    }

# ==========================================
# QUICK OPTIMIZE — PROMPTCRAFT GROQ
# ==========================================

# Basic in-memory rate limiter.
# Maximum 10 requests per IP address per minute.

quick_request_history = defaultdict(list)

QUICK_RATE_LIMIT = 10
QUICK_RATE_WINDOW = 60


@app.post("/quick-optimize")
async def quick_optimize(
    request: QuickOptimizeRequest,
    client_request: Request
):

    # Validate prompt contents.
    prompt = request.prompt.strip()

    if not prompt:
        raise HTTPException(
            status_code=400,
            detail="Please enter a prompt to optimize."
        )

    # Basic request rate limiting.
    client_ip = (
        client_request.client.host
        if client_request.client
        else "unknown"
    )

    current_time = time.time()

    recent_requests = [
        timestamp
        for timestamp in quick_request_history[client_ip]
        if current_time - timestamp < QUICK_RATE_WINDOW
    ]

    if len(recent_requests) >= QUICK_RATE_LIMIT:
        raise HTTPException(
            status_code=429,
            detail="Too many requests. Please wait a minute and try again."
        )

    recent_requests.append(current_time)
    quick_request_history[client_ip] = recent_requests

    # Retrieve PromptCraft's private Groq credentials.
    groq_api_key = os.getenv("GROQ_API_KEY")
    groq_model = os.getenv("GROQ_MODEL")

    if not groq_api_key or not groq_model:
        raise HTTPException(
            status_code=503,
            detail="Quick Optimize is temporarily unavailable. Please try again later."
        )

    # Generate one optimized prompt.
    optimized_prompt = await call_ai(
        provider="groq",
        api_key=groq_api_key,
        model=groq_model,
        system=QUICK_OPTIMIZE_SYSTEM,
        user=prompt
    )

    return {
        "status": "success",
        "original_prompt": prompt,
        "optimized_prompt": optimized_prompt.strip(),
        "provider": "groq",
        "mode": "quick"
    }


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/health")
async def health():

    return {
        "status": "ok",
        "version": "2.0.0",
        "providers": list(PROVIDERS.keys())
    }
