from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
from model_predict import generate_predictions
import re

app = Flask(__name__)
CORS(app)

GUIDE_DIR = os.path.join(os.getcwd(), 'generated_guides')
os.makedirs(GUIDE_DIR, exist_ok=True)

@app.route('/')
def home():
    return "Welcome to the AI Prototype to Product Transition Tool!"

@app.route('/generate-guide', methods=['POST'])
def generate_guide():
    try:
        data = request.json
        product_type = data.get('productType', '').strip().lower()
        product_description = data.get('productDescription', '').strip().lower()
        estimated_budget = data.get('estimatedBudget', 'Not Provided').strip()
        product_stage = data.get('productStage', '').strip().lower()

        predictions = generate_predictions(product_type, product_description, estimated_budget, product_stage)

        guide_id = f"guide_{len(os.listdir(GUIDE_DIR)) + 1}"
        guide_file = os.path.join(GUIDE_DIR, f"{guide_id}.html")

        html_content = generate_html_guide(predictions, guide_id)

        with open(guide_file, 'w', encoding='utf-8') as f:
            f.write(html_content)

        return jsonify({'guideUrl': f"/guides/{guide_id}.html"})

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/guides/<filename>')
def serve_guide(filename):
    return send_from_directory(GUIDE_DIR, filename)

def generate_html_guide(predictions, guide_id):
    return f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Product Development Guide - {guide_id}</title>

        <!-- Bootstrap CSS -->
        <link href="https://stackpath.bootstrapcdn.com/bootstrap/4.5.2/css/bootstrap.min.css" rel="stylesheet">

        <!-- Custom Styles -->
        <style>
            body {{
                background-color: #f8f9fa;
                font-family: Arial, sans-serif;
            }}
            .container {{
                max-width: 900px;
                margin: 30px auto;
                background: white;
                padding: 20px;
                border-radius: 8px;
                box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
            }}
            .card {{
                margin-bottom: 20px;
            }}
            .currency-symbol {{
                font-weight: bold;
                color: #28a745;
            }}
            .section-title {{
                font-size: 1.4rem;
                font-weight: bold;
                color: #007bff;
                margin-bottom: 10px;
                text-align: center;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1 class="text-center mb-4">Product Development Guide</h1>
            {generate_sections(predictions)}
        </div>

        <!-- Bootstrap JS and dependencies -->
        <script src="https://code.jquery.com/jquery-3.5.1.slim.min.js"></script>
        <script src="https://cdn.jsdelivr.net/npm/@popperjs/core@2.9.3/dist/umd/popper.min.js"></script>
        <script src="https://stackpath.bootstrapcdn.com/bootstrap/4.5.2/js/bootstrap.min.js"></script>
    </body>
    </html>
    """


def format_text(text):
    """
    Formats text by:
    - Removing asterisks used for emphasis
    - Replacing dollar signs with Indian rupee symbols
    - Converting Markdown-style bold and italics to HTML tags
    - Preserving line breaks
    - Formatting bullet points into HTML lists
    """



    text = text.replace('*', '')

    # text = re.sub(r'([^:]+):', r'<strong>\1:</strong>', text)

    # Replace dollar signs with Indian rupee symbols
    text = text.replace('$', '₹')

    # Convert Markdown-style bold (**text**) and italics (*text*) to HTML tags
    text = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'\*(.*?)\*', r'<em>\1</em>', text)

    # Preserve line breaks
    text = text.replace('\n', '<br>')

    # Format bullet points into HTML lists
    lines = text.split('<br>')
    formatted_lines = []
    in_list = False

    for line in lines:
        if re.match(r'^\s*[-•]\s+', line):
            if not in_list:
                formatted_lines.append('<ul>')
                in_list = True
            formatted_lines.append(f'<li>{line.strip()[1:].strip()}</li>')
        else:
            if in_list:
                formatted_lines.append('</ul>')
                in_list = False
            formatted_lines.append(line)

    if in_list:
        formatted_lines.append('</ul>')

    return '<br>'.join(formatted_lines)

def generate_sections(predictions):
    sections = ""
    for key, value in predictions.items():
        formatted_value = format_text(value)  # Use the improved text formatter
        sections += f"""
        <div class="card">
            <div class="card-header section-title">{key}</div>
            <div class="card-body">
                <p class="card-text">{formatted_value or 'N/A'}</p>
            </div>
        </div>
        """
    return sections

if __name__ == '__main__':
    app.run(debug=True)
