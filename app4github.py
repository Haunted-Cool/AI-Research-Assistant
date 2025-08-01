from flask import Flask, render_template, request, jsonify
import os
import sqlite3
from datetime import datetime
import json
import requests

app = Flask(__name__)

# Hugging Face API configuration
HF_API_URL = "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.3"
HF_API_TOKEN = "Your_api_token"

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
    """Get humanized AI response from Hugging Face Mistral-7B-Instruct-v0.3"""
    try:
        if response_type == "full":
            prompt = f"""
            You are a friendly, knowledgeable tutor who loves helping students learn! 
            A student just asked: "{question}"
            
            Please respond in a warm, encouraging way with this JSON format:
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
            """
        elif response_type == "slower":
            prompt = f"""
            You're a patient tutor who loves breaking down complex topics step by step!
            A student wants to understand this better: "{question}"
            
            Take your time and explain it like you're sitting with them over coffee, 
            breaking everything down into digestible pieces. Use this JSON format:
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
            """
        elif response_type == "quiz":
            prompt = f"""
            You're a fun teacher who loves making learning engaging!
            Create an interactive quiz about: "{question}"
            
            Make the questions feel like a friendly conversation, not a scary test.
            Use this JSON format:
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
            """
        
        headers = {
            "Authorization": f"Bearer {HF_API_TOKEN}",
            "Content-Type": "application/json"
        }
        payload = {
            "inputs": prompt,
            "parameters": {
                "max_new_tokens": 1000,
                "temperature": 0.8,
                "return_full_text": False,
                "do_sample": True,
                "top_p": 0.9
            }
        }
        response = requests.post(HF_API_URL, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        result = response.json()
        
        # Hugging Face returns a list of dicts with 'generated_text'
        if isinstance(result, list) and 'generated_text' in result[0]:
            text = result[0]['generated_text']
        elif isinstance(result, dict) and 'error' in result:
            return {
                "error": f"Oops! Something went wrong: {result['error']}",
                "summary": "I'm having trouble thinking right now, but don't worry - let's try again in a moment!",
                "definitions": {},
                "examples": []
            }
        else:
            text = str(result)
        
        # Try to extract JSON from the model output
        try:
            json_start = text.find('{')
            json_end = text.rfind('}') + 1
            json_str = text[json_start:json_end]
            data = json.loads(json_str)
            
            # Add humanized error handling
            if not data.get('summary'):
                data['summary'] = "I'm still learning about this topic, but here's what I understand so far!"
            if not data.get('definitions'):
                data['definitions'] = {"key_concept": "This is an important idea to remember"}
            if not data.get('examples'):
                data['examples'] = [{
                    "type": "helpful_tip",
                    "content": "Here's a helpful way to think about this",
                    "solution": "This approach often works well for understanding the topic"
                }]
            
            return data
        except Exception as e:
            return {
                "error": f"I got a bit confused with my response, but here's what I was trying to say: {str(e)}",
                "raw": text,
                "summary": "Let me try to explain this in a simpler way - sometimes I get a bit tangled up!",
                "definitions": {"main_idea": "The core concept we're exploring"},
                "examples": [{
                    "type": "simple_example",
                    "content": "Think of it like this...",
                    "solution": "This helps make the concept clearer"
                }]
            }
    except Exception as e:
        return {
            "error": f"Oops! I'm having a moment: {str(e)}",
            "summary": "Don't worry - sometimes I need a little break to think clearly!",
            "definitions": {"patience": "Learning takes time, and that's perfectly normal"},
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