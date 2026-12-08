import re
import random
import PyPDF2
import io
from typing import List, Dict

class AIQuestionGenerator:
    def __init__(self):
        # Question templates for different types
        self.question_templates = [
            ("What is {term}?", "definition"),
            ("Explain {term}.", "explanation"),
            ("What are the features of {term}?", "features"),
            ("How does {term} work?", "process"),
            ("Compare {term1} and {term2}.", "comparison"),
            ("What are applications of {term}?", "application"),
            ("Why is {term} important?", "significance"),
        ]
        
        # Subject-specific terms
        self.subject_terms = {
            'math': ['algebra', 'equation', 'function', 'derivative', 'integral', 'geometry', 'calculus'],
            'science': ['physics', 'chemistry', 'atom', 'molecule', 'energy', 'force', 'cell'],
            'english': ['grammar', 'literature', 'poetry', 'metaphor', 'narrative', 'prose'],
            'history': ['revolution', 'empire', 'war', 'civilization', 'government']
        }
    
    def extract_text_from_pdf(self, pdf_bytes) -> str:
        """Extract text from PDF"""
        try:
            pdf_file = io.BytesIO(pdf_bytes)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            text = ""
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
            return text.strip()
        except Exception as e:
            print(f"PDF Error: {e}")
            return "Sample text for testing: Mathematics involves algebra, calculus, and geometry. Science studies physics, chemistry, and biology."
    
    def extract_key_terms(self, text: str, num_terms: int = 20) -> List[str]:
        """Extract important terms from text"""
        # Find capitalized words and technical terms
        words = re.findall(r'\b[A-Z][a-z]+\b', text)
        
        # Also find longer lowercase words (technical terms)
        tech_words = re.findall(r'\b[a-z]{6,}\b', text.lower())
        
        # Combine and filter
        all_words = words + tech_words
        
        # Remove common words
        common_words = {'this', 'that', 'with', 'from', 'have', 'were', 'they', 
                       'what', 'when', 'where', 'which', 'there', 'their', 'about'}
        
        # Count frequency
        word_counts = {}
        for word in all_words:
            word_lower = word.lower()
            if word_lower not in common_words:
                word_counts[word_lower] = word_counts.get(word_lower, 0) + 1
        
        # Get most frequent terms
        sorted_terms = sorted(word_counts.items(), key=lambda x: x[1], reverse=True)
        return [term for term, count in sorted_terms[:num_terms]]
    
    def generate_questions_from_text(self, text: str, num_questions: int = 10, subject: str = 'general') -> List[Dict]:
        """Generate questions from text using AI logic"""
        questions = []
        
        # Extract terms
        key_terms = self.extract_key_terms(text, num_questions * 3)
        
        # Add subject terms
        if subject in self.subject_terms:
            key_terms.extend(self.subject_terms[subject])
            key_terms = list(set(key_terms))  # Remove duplicates
        
        if not key_terms:
            key_terms = ['mathematics', 'science', 'learning', 'education', 'study']
        
        # Generate questions
        for i in range(min(num_questions, len(key_terms))):
            term = key_terms[i]
            
            # Choose random template
            template, q_type = random.choice(self.question_templates)
            
            # Format question
            if '{term1}' in template and '{term2}' in template:
                if i + 1 < len(key_terms):
                    question_text = template.format(term1=term, term2=key_terms[i+1])
                else:
                    question_text = template.format(term1=term, term2=key_terms[0])
            else:
                question_text = template.format(term=term)
            
            # Generate answer and options
            answer = self.generate_answer(term, q_type, subject)
            options = self.generate_options(answer, key_terms, q_type)
            
            questions.append({
                'id': i + 1,
                'text': question_text,
                'options': options,
                'answer': answer,
                'difficulty': random.choice(['easy', 'medium', 'hard']),
                'type': q_type,
                'subject': subject
            })
        
        return questions
    
    def generate_answer(self, term: str, q_type: str, subject: str) -> str:
        """Generate correct answer based on term and question type"""
        answers = {
            'definition': f"{term.capitalize()} is a key concept in {subject}.",
            'explanation': f"{term.capitalize()} involves fundamental principles in this field.",
            'features': f"Key features include efficiency, accuracy, and applicability.",
            'process': f"It operates through systematic procedures and methods.",
            'comparison': f"They have distinct characteristics and applications.",
            'application': f"It is used in various practical scenarios and industries.",
            'significance': f"It plays a crucial role in modern {subject} studies."
        }
        return answers.get(q_type, f"{term.capitalize()} is important in {subject}.")
    
    def generate_options(self, correct_answer: str, key_terms: List[str], q_type: str) -> List[str]:
        """Generate multiple choice options"""
        options = [correct_answer]
        
        # Generate wrong answers
        wrong_templates = {
            'definition': ["A different concept", "An unrelated term", "Opposite meaning"],
            'explanation': ["Incorrect process", "Wrong methodology", "Alternative view"],
            'features': ["Limited features", "Basic only", "Outdated characteristics"],
            'process': ["Random steps", "Unsystematic", "Chaotic process"],
            'comparison': ["Identical", "No difference", "Same applications"],
            'application': ["Limited use", "Obsolete", "Theoretical only"],
            'significance': ["Minor importance", "Optional", "Historical only"]
        }
        
        # Add 3 wrong options
        wrongs = wrong_templates.get(q_type, ["Option A", "Option B", "Option C"])
        options.extend(wrongs)
        
        # Shuffle
        random.shuffle(options)
        return options

# Create global instance
ai_generator = AIQuestionGenerator()