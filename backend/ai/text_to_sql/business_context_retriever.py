import re
from sqlalchemy.orm import Session
from ...platform_db.models.glossary import GlossaryTerm
from typing import List, Dict

class BusinessContextRetriever:
    def __init__(self, db: Session, connection_id: int):
        self.db = db
        self.connection_id = connection_id

    def retrieve_context(self, question: str) -> List[Dict[str, str]]:
        """
        Scans the user's question for terms defined in the Glossary.
        Returns a list of matching term definitions.
        """
        all_terms = self.db.query(GlossaryTerm).filter(GlossaryTerm.connection_id == self.connection_id).all()
        
        matches = []
        question_lower = question.lower()
        
        for term_obj in all_terms:
            # Simple keyword matching. In a real system, we'd use NLP or vector search.
            if re.search(r'\b' + re.escape(term_obj.term.lower()) + r'\b', question_lower):
                matches.append({
                    "term": term_obj.term,
                    "definition": term_obj.definition
                })
                
        return matches
