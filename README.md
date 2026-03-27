# Currency Converter using Hugging Face

This app converts currencies using real exchange rates and can also understand natural language prompts using a Hugging Face model.

## Features
- Manual currency conversion
- AI-based text parsing
- Real-time exchange rates
- Gradio UI

## Project Structure

```bash
currency-converter-hf/
│
├── app.py
├── requirements.txt
├── .env.example
├── README.md
│
└── utils/
    ├── ai_parser.py
    ├── converter.py
    └── currencies.py