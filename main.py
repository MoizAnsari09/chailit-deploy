
from agents import Agent , Runner , AsyncOpenAI , OpenAIChatCompletionsModel , RunConfig 
from dotenv import load_dotenv
import os
import chainlit as cl
from openai.types.responses import ResponseTextDeltaEvent

load_dotenv()

gemini_api_key = os.getenv("GEMINI-API-KEY")
if not gemini_api_key:
    raise ValueError("GEMINI-API-KEY is not set in envoirnment veriable")

external_client = AsyncOpenAI(
    api_key=gemini_api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)
model = OpenAIChatCompletionsModel(
    openai_client =  external_client,
    model="gemini-2.5-flash",
)
config = RunConfig(
    model=model,
    model_provider = external_client,
    tracing_disabled=True, 
) 
## ---------------- AGENTS ----------------
frontend_agent = Agent(
    name="Frontend Agent",
    instructions="You are a frontend developer expert. Answer questions about HTML, CSS, JavaScript, React, Next.js, and UI/UX."
)

backend_agent = Agent(
    name="Backend Agent",
    instructions="You are a backend developer expert. Answer questions about Python, Node.js, APIs, databases, authentication, etc."
)

web_dev_agent = Agent(
    name="Web Developer Agent",
    instructions="""
You are a generalist web developer who decides whether a question is about frontend or backend.

- If the user asks about UI, HTML, CSS, React, Next.js, Tailwind, etc., **handoff to the Frontend Agent**.
- If the user asks about APIs, databases, servers, backend frameworks, authentication, etc., **handoff to the Backend Agent**.
- If unrelated to both, politely decline.
""",
handoffs=[frontend_agent,backend_agent]
)
@cl.on_chat_start
async def hendle_start():
    cl.user_session.set("history",[])
    await cl.Message(content="Helow from Moiz Ansari How can i help you today").send()

@cl.on_message
async def handle_message(message: cl.Message):


    history = cl.user_session.get("history")
    history.append({"role":"user","content":message.content})

    msg = cl.Message(content="")
    await msg.send()

    result = Runner.run_streamed(
        web_dev_agent,
        input=history,
        run_config=config
    )

    async for event in result.stream_events():
        if event.type == "raw_response_event" and isinstance(event.data,ResponseTextDeltaEvent):
            await msg.stream_token(event.data.delta)
    history.append({"role":"assistant","content":result.final_output})
    cl.user_session.set("history",history)
#     # await cl.Message(content=result.final_output).send()