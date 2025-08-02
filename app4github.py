from flask import Flask, render_template, request, jsonify
import os
import sqlite3
from datetime import datetime
import json
import google.generativeai as genai

app = Flask(__name__)

# Gemini API configuration
GEMINI_API_KEY = "YOUR_API_KEY"  
genai.configure(api_key=GEMINI_API_KEY)

# Database setup
def init_db():
    conn = sqlite3.connect('research_assistant.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS questions
        (id INTEGER PRIMARY KEY AUTOINCREMENT,
         question TEXT NOT NULL,
         summary TEXT,
         definitions TEXT,
         examples TEXT,
         timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)
    ''')
    conn.commit()
    conn.close()

def get_ai_response(question, response_type="full"):
    """Get humanized AI response from Google Gemini"""
    try:
        # Initialize Gemini model
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        if response_type == "full":
            prompt = f"""You are a friendly, knowledgeable tutor who loves helping students learn! 

A student just asked: "{question}"

Please respond in a warm, encouraging way with this exact JSON format (no extra text before or after):
{{
    "summary": "A friendly, conversational summary that explains the topic in simple terms (like you're talking to a friend)",
    "definitions": {{
        "key_term_1": "A clear, friendly definition that's easy to understand",
        "key_term_2": "Another important term explained in simple language"
    }},
    "examples": [
        {{
            "type": "real_world_example",
            "content": "A practical example that shows how this works in real life",
            "solution": "A friendly explanation of why this example works"
        }}
    ]
}}

Make it feel like you're having a casual conversation with a friend who's curious about learning!
Use encouraging language and make complex topics feel approachable.
Only respond with the JSON, no additional text."""
        elif response_type == "slower":
            prompt = f"""You're a patient tutor who loves breaking down complex topics step by step!

A student wants to understand this better: "{question}"

Take your time and explain it like you're sitting with them over coffee, 
breaking everything down into digestible pieces. Use this exact JSON format:
{{
    "summary": "A detailed, step-by-step explanation that builds understanding gradually",
    "definitions": {{
        "term_1": "A thorough definition with extra context and examples",
        "term_2": "Another term explained with helpful analogies"
    }},
    "examples": [
        {{
            "type": "step_by_step",
            "content": "A detailed example that walks through each step",
            "solution": "A patient explanation of each step and why it matters"
        }}
    ]
}}

Be encouraging and supportive - learning takes time and that's totally okay!
Only respond with the JSON, no additional text."""
        elif response_type == "quiz":
            prompt = f"""You're a fun teacher who loves making learning engaging!
Create an interactive quiz about: "{question}"

Make the questions feel like a friendly conversation, not a scary test.
Use this exact JSON format:
{{
    "summary": "A brief, encouraging overview of what we'll learn",
    "definitions": {{
        "quiz_concept_1": "A friendly definition to help with the quiz",
        "quiz_concept_2": "Another helpful term for the quiz"
    }},
    "examples": [
        {{
            "type": "quiz_question",
            "content": "A fun, conversational quiz question that feels like a friendly challenge",
            "solution": "An encouraging explanation of the answer with helpful tips"
        }}
    ]
}}

Make it feel like a fun learning game, not a stressful test!
Only respond with the JSON, no additional text."""
        
        print(f"Sending request to Gemini API...")
        
        # Generate response from Gemini
        response = model.generate_content(prompt)
        
        if not response.text:
            print("Gemini returned empty response")
            return {
                "error": "Gemini returned empty response",
                "summary": "I'm having trouble thinking right now, but let's try again!",
                "definitions": {"connection": "Sometimes I need a moment to think"},
                "examples": []
            }
        
        text = response.text.strip()
        print(f"Gemini response: {text}")
        
        # Try to extract JSON from the model output
        try:
            # Look for JSON in the response
            json_start = text.find('{')
            json_end = text.rfind('}') + 1
            
            if json_start == -1 or json_end == 0:
                print("No JSON found in response")
                return {
                    "error": "Could not find JSON in response",
                    "summary": "I'm still learning how to format my thoughts properly!",
                    "definitions": {"formatting": "Sometimes I need help organizing my ideas"},
                    "examples": []
                }
            
            json_str = text[json_start:json_end]
            print(f"Attempting to parse JSON: {json_str}")
            
            data = json.loads(json_str)
            
            # Validate the response structure
            if not isinstance(data, dict):
                raise ValueError("Response is not a dictionary")
            
            # Ensure required fields exist
            if not data.get('summary'):
                data['summary'] = "Here's what I understand about this topic!"
            if not data.get('definitions'):
                data['definitions'] = {"main_concept": "This is the key idea we're exploring"}
            if not data.get('examples'):
                data['examples'] = [{
                    "type": "helpful_tip",
                    "content": "Here's a helpful way to think about this",
                    "solution": "This approach often works well for understanding the topic"
                }]
            
            print(f"Successfully parsed response: {data}")
            return data
            
        except json.JSONDecodeError as e:
            print(f"JSON decode error: {e}")
            print(f"Raw text: {text}")
            return {
                "error": f"Could not parse response as JSON: {str(e)}",
                "summary": "I got a bit tangled up with my response format, but here's what I was trying to say!",
                "definitions": {"formatting": "Sometimes I need help organizing my thoughts properly"},
                "examples": [{
                    "type": "simple_explanation",
                    "content": "Let me try to explain this more simply",
                    "solution": "This should help make the concept clearer"
                }]
            }
        except Exception as e:
            print(f"Unexpected error parsing response: {e}")
            return {
                "error": f"Unexpected error: {str(e)}",
                "summary": "I'm having a moment, but don't worry - let's try again!",
                "definitions": {"patience": "Learning takes time, and that's perfectly normal"},
                "examples": []
            }
            
    except Exception as e:
        print(f"Gemini API error: {e}")
        return {
            "error": f"Gemini API error: {str(e)}",
            "summary": "I'm having trouble connecting to my brain right now, but let's try again!",
            "definitions": {"connection": "Sometimes I need a moment to think"},
            "examples": []
        }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/ask', methods=['POST'])
def ask_question():
    data = request.get_json()
    question = data.get('question', '')
    response_type = data.get('response_type', 'full')
    
    if not question:
        return jsonify({"error": "Hey! I'd love to help, but I need to know what you're curious about!"}), 400
    
    print(f"Received question: {question} (type: {response_type})")
    
    # Get AI response
    ai_response = get_ai_response(question, response_type)
    
    # Store in database
    try:
        conn = sqlite3.connect('research_assistant.db')
        c = conn.cursor()
        c.execute('''
            INSERT INTO questions (question, summary, definitions, examples)
            VALUES (?, ?, ?, ?)
        ''', (
            question,
            ai_response.get('summary', ''),
            json.dumps(ai_response.get('definitions', {})),
            json.dumps(ai_response.get('examples', []))
        ))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Database error: {e}")
    
    return jsonify(ai_response)

@app.route('/history')
def get_history():
    try:
        conn = sqlite3.connect('research_assistant.db')
        c = conn.cursor()
        c.execute('SELECT * FROM questions ORDER BY timestamp DESC LIMIT 10')
        questions = c.fetchall()
        conn.close()
        
        history = []
        for q in questions:
            history.append({
                'id': q[0],
                'question': q[1],
                'summary': q[2],
                'definitions': json.loads(q[3]) if q[3] else {},
                'examples': json.loads(q[4]) if q[4] else [],
                'timestamp': q[5]
            })
        
        return jsonify(history)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    init_db()
    app.run(debug=True) 
