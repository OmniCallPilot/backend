import re
from datetime import datetime
from typing import Optional, Dict, Any
from schemas.webhook import ParsedCallData


class TranscriptParser:
    """Service for parsing call transcripts and extracting structured data"""
    
    # Time patterns
    TIME_PATTERNS = [
        r'\b(\d{1,2}):(\d{2})\s*(AM|PM|am|pm)\b',
        r'\b(\d{1,2})\s*(AM|PM|am|pm)\b',
        r'\b(\d{1,2}):(\d{2})\b',
        r'\b(at|around|by)\s+(\d{1,2}):?(\d{2})?\s*(AM|PM|am|pm)?\b',
        r'\b(\d{1,2})\s*(o\'?clock|oclock)\b',
        r'\b(tonight|tomorrow|today|this afternoon|this evening|this morning)\b',
    ]
    
    # Price patterns
    PRICE_PATTERNS = [
        r'\$(\d+(?:\.\d{2})?)',
        r'(\d+(?:\.\d{2})?)\s*dollars?',
        r'(\d+(?:\.\d{2})?)\s*bucks?',
        r'cost[s]?\s+(?:is\s+)?\$?(\d+(?:\.\d{2})?)',
        r'price\s+(?:is\s+)?\$?(\d+(?:\.\d{2})?)',
    ]
    
    # Availability keywords
    AVAILABLE_KEYWORDS = [
        'available', 'yes', 'sure', 'can do', 'free', 'open', 'sounds good',
        'works for me', 'that works', 'perfect', 'great'
    ]
    
    UNAVAILABLE_KEYWORDS = [
        'unavailable', 'no', 'can\'t', 'cannot', 'busy', 'booked', 'full',
        'sorry', 'not available', 'no time', 'too busy'
    ]
    
    MAYBE_KEYWORDS = [
        'maybe', 'might', 'possibly', 'could', 'let me check', 'not sure',
        'depends', 'might be able'
    ]
    
    # Refusal patterns
    REFUSAL_PATTERNS = [
        r'(?:reason|because|why).*?(?:busy|booked|full|not available)',
        r'(?:can\'t|cannot).*?(?:reason|because)',
        r'(?:sorry|unfortunately).*?(?:because|reason)',
    ]
    
    def parse_transcript(self, transcript: str) -> ParsedCallData:
        """
        Parse transcript and extract structured data:
        - Proposed time
        - Proposed price
        - Refusal reason
        - Availability status
        """
        if not transcript:
            return ParsedCallData()
        
        transcript_lower = transcript.lower()
        
        # Extract proposed time
        proposed_time = self._extract_time(transcript)
        
        # Extract proposed price
        proposed_price = self._extract_price(transcript)
        
        # Determine availability status
        availability_status = self._determine_availability(transcript_lower)
        
        # Extract refusal reason
        refusal_reason = self._extract_refusal_reason(transcript_lower)
        
        # Extract additional entities
        extracted_entities = self._extract_entities(transcript)
        
        return ParsedCallData(
            proposed_time=proposed_time,
            proposed_price=proposed_price,
            refusal_reason=refusal_reason,
            availability_status=availability_status,
            additional_notes=transcript[:500] if len(transcript) > 500 else transcript,
            extracted_entities=extracted_entities
        )
    
    def _extract_time(self, transcript: str) -> Optional[datetime]:
        """Extract proposed time from transcript"""
        # Try to find time patterns
        for pattern in self.TIME_PATTERNS:
            matches = re.finditer(pattern, transcript, re.IGNORECASE)
            for match in matches:
                try:
                    # Simple time extraction - in production, use a more robust NLP library
                    time_str = match.group(0)
                    # This is a simplified parser - enhance with dateutil or similar
                    # For now, return None and let the frontend handle display
                    # In production, use libraries like dateparser or spaCy
                    return None  # Placeholder - implement full date/time parsing
                except:
                    continue
        
        return None
    
    def _extract_price(self, transcript: str) -> Optional[float]:
        """Extract proposed price from transcript"""
        for pattern in self.PRICE_PATTERNS:
            matches = re.finditer(pattern, transcript, re.IGNORECASE)
            for match in matches:
                try:
                    # Extract the numeric value
                    price_str = match.group(1) if match.groups() else match.group(0)
                    # Remove $ and parse
                    price_str = price_str.replace('$', '').strip()
                    price = float(price_str)
                    return price
                except (ValueError, IndexError):
                    continue
        
        return None
    
    def _determine_availability(self, transcript_lower: str) -> Optional[str]:
        """Determine availability status from transcript"""
        # Check for available keywords
        for keyword in self.AVAILABLE_KEYWORDS:
            if keyword in transcript_lower:
                return "available"
        
        # Check for unavailable keywords
        for keyword in self.UNAVAILABLE_KEYWORDS:
            if keyword in transcript_lower:
                return "unavailable"
        
        # Check for maybe keywords
        for keyword in self.MAYBE_KEYWORDS:
            if keyword in transcript_lower:
                return "maybe"
        
        # Check for "busy" explicitly
        if 'busy' in transcript_lower:
            return "unavailable"
        
        return None
    
    def _extract_refusal_reason(self, transcript_lower: str) -> Optional[str]:
        """Extract refusal reason from transcript"""
        for pattern in self.REFUSAL_PATTERNS:
            matches = re.finditer(pattern, transcript_lower, re.IGNORECASE)
            for match in matches:
                # Extract the sentence containing the refusal
                start = max(0, match.start() - 50)
                end = min(len(transcript_lower), match.end() + 50)
                reason = transcript_lower[start:end].strip()
                return reason.capitalize()
        
        # Check for common refusal phrases
        refusal_phrases = [
            'too busy', 'already booked', 'no availability', 'fully booked',
            'not taking new clients', 'closed', 'on vacation'
        ]
        
        for phrase in refusal_phrases:
            if phrase in transcript_lower:
                return phrase.replace('_', ' ').title()
        
        return None
    
    def _extract_entities(self, transcript: str) -> Dict[str, Any]:
        """Extract additional entities from transcript"""
        entities = {}
        
        # Extract phone numbers
        phone_pattern = r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'
        phones = re.findall(phone_pattern, transcript)
        if phones:
            entities['phone_numbers'] = phones
        
        # Extract email addresses
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, transcript)
        if emails:
            entities['emails'] = emails
        
        # Extract dates (simple pattern)
        date_pattern = r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b'
        dates = re.findall(date_pattern, transcript)
        if dates:
            entities['dates'] = dates
        
        return entities
