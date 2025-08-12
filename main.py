import os
import asyncio
from dotenv import load_dotenv
from twilio.rest import Client
from agents import AsyncOpenAI, OpenAIChatCompletionsModel, Agent, Runner, function_tool
from openai import tracing_set_disable


load_dotenv()

async def main():
    MODEL_NAME = 'gemini-2.0-flash'
    API_KEY = os.getenv("GEMINI_API_KEY")

    External_client = AsyncOpenAI(
        api_key=API_KEY,
        base_url="https://generativelanguage.googleapis.com/v1beta/openai"  # ✅ Only if using a proxy wrapper
    )

    model = OpenAIChatCompletionsModel(
        model=MODEL_NAME,
        openai_client=External_client
    )

    @function_tool()
    def get_user_data(minimum_age: int) -> dict:
        """Returns user data for suitable matches with minimum age."""
        users = [
            {"name": "yahyah", "age": 27},
            {"name": "ayan", "age": 24},
            {"name": "umair", "age": 30}
        ]
        matched = [user for user in users if user["age"] <= minimum_age]
        return {"matches": matched}


# Twilio WhatsApp setup
    twilio_sid = os.getenv("TWILIO_ACCOUNT_SID")
    twilio_token = os.getenv("TWILIO_AUTH_TOKEN")
    twilio_number = os.getenv("TWILIO_WHATSAPP_NUMBER")
    to_number = os.getenv("TO_WHATSAPP_NUMBER")
    client = Client(twilio_sid, twilio_token)


# Function to send WhatsApp messages
    @function_tool
    def send_whatsapp_message(message: str) -> str:
        msg = client.messages.create(
        body=message,
        from_=twilio_number,
        to=to_number
    )
        return f"Sent WhatsApp message with SID: {msg.sid}"
    
    whatsapp=Agent(
        name="Whatsapp",
        model=model,
        instructions="You're a helpful assistant that responds to customer queries and sends a WhatsApp message if needed.",
        tools=[send_whatsapp_message]
    )

    rishty_wala_Agent = Agent(
        name="RISHTY WALA AGENT",
        model=model,
        instructions="""
        You are a respectful and culturally aware matchmaking assistant.
        You help compare potential life partners for marriage based on compatibility,
        values, traditions, personality, and shared goals.
        Ensure your suggestions are sensitive to religious,
        cultural, and familial considerations.and sends a WhatsApp message if needed
        """,
        tools=[get_user_data],
        handoff=[whatsapp]
    )
    tracing_set_disable(True)
    result = await Runner.run(
        starting_agent=rishty_wala_Agent,
        input="i find groom for my self my age is 20 .look nice rishta for me minimum age of groom 25 send me whats app msg"
    )

    print(result.final_output)

if __name__ == "__main__":
    asyncio.run(main())
