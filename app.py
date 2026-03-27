import gradio as gr
from dotenv import load_dotenv

from utils.ai_parser import parse_conversion_prompt
from utils.converter import convert_currency
from utils.currencies import CURRENCY_OPTIONS

load_dotenv()


def convert_with_form(amount, from_currency, to_currency):
    try:
        if amount is None:
            return "Please enter an amount."

        result = convert_currency(float(amount), from_currency, to_currency)

        return (
            f"### Conversion Result\n\n"
            f"**{result['amount']} {result['from']} = {result['converted_amount']} {result['to']}**\n\n"
            f"- Rate: `1 {result['from']} = {result['rate']} {result['to']}`\n"
            f"- Rate date: `{result['date']}`"
        )
    except Exception as e:
        return f"Error: {str(e)}"


def convert_with_ai(prompt):
    try:
        parsed = parse_conversion_prompt(prompt)

        amount = parsed.get("amount")
        from_currency = parsed.get("from_currency")
        to_currency = parsed.get("to_currency")

        if amount is None or not from_currency or not to_currency:
            return (
                "Could not understand the full conversion request.\n\n"
                f"Parsed data: {parsed}\n\n"
                "Try something like:\n"
                "- convert 100 usd to inr\n"
                "- 500 rupees to dollars\n"
                "- 25 eur to gbp"
            )

        result = convert_currency(float(amount), from_currency, to_currency)

        extra_msg = ""
        if "warning" in parsed:
            extra_msg = f"\n\n**Parser note:** {parsed['warning']}"

        return (
            f"### AI Conversion Result\n\n"
            f"User prompt: `{prompt}`\n\n"
            f"Parsed as:\n"
            f"- Amount: `{amount}`\n"
            f"- From: `{from_currency}`\n"
            f"- To: `{to_currency}`\n\n"
            f"**{result['amount']} {result['from']} = {result['converted_amount']} {result['to']}**\n\n"
            f"- Rate: `1 {result['from']} = {result['rate']} {result['to']}`\n"
            f"- Rate date: `{result['date']}`"
            f"{extra_msg}"
        )

    except Exception as e:
        return f"Error: {str(e)}"


with gr.Blocks(title="Currency Converter using Hugging Face") as demo:
    gr.Markdown(
        """
# Currency Converter App using Hugging Face
Convert currencies in two ways:

1. **Manual Form Conversion**
2. **AI Prompt Conversion**  
   Example: `convert 500 rupees to dollars`
"""
    )

    with gr.Tab("Form Converter"):
        amount_input = gr.Number(label="Amount", value=100)
        from_dropdown = gr.Dropdown(
            choices=CURRENCY_OPTIONS,
            value="USD",
            label="From Currency"
        )
        to_dropdown = gr.Dropdown(
            choices=CURRENCY_OPTIONS,
            value="INR",
            label="To Currency"
        )
        form_button = gr.Button("Convert")
        form_output = gr.Markdown()

        form_button.click(
            fn=convert_with_form,
            inputs=[amount_input, from_dropdown, to_dropdown],
            outputs=form_output
        )

    with gr.Tab("AI Converter"):
        ai_prompt = gr.Textbox(
            label="Type your conversion request",
            placeholder="Example: convert 100 usd to inr"
        )
        ai_button = gr.Button("Convert with AI")
        ai_output = gr.Markdown()

        ai_button.click(
            fn=convert_with_ai,
            inputs=ai_prompt,
            outputs=ai_output
        )

demo.launch()