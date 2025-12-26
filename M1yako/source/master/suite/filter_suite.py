"""
M1yako Filter Suite
Contains various filters for content moderation, safety, and response control
"""

import re
from typing import Dict, List, Any, Optional
from abc import ABC, abstractmethod
import json
import time


class BaseFilter(ABC):
    """Abstract base class for all filters"""
    
    def __init__(self, name: str, enabled: bool = True):
        self.name = name
        self.enabled = enabled
        self.stats = {
            'processed': 0,
            'blocked': 0,
            'modified': 0,
            'last_processed': None
        }
    
    @abstractmethod
    def apply(self, content: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Apply the filter to content
        Returns: dict with 'content', 'allowed', 'modified', 'reason'
        """
        pass


class ProfanityFilter(BaseFilter):
    """Filters profanity and inappropriate language"""
    
    def __init__(self, enabled: bool = True, filter_level: str = "moderate"):
        super().__init__("profanity_filter", enabled)
        self.filter_level = filter_level
        
        # Define profanity lists based on severity
        self.moderate_profanity = {
            "damn", "hell", "crap", "ass", "bastard", "bitch", 
            "bloody", "bugger", "damn", "damn it", "friggin", "goddamn"
        }
        
        self.severe_profanity = {
            "fuck", "shit", "cunt", "dick", "piss", "pussy", 
            "slut", "whore", "nigger", "fucker", "motherfucker"
        }
        
        # Censor patterns
        self.censor_patterns = {
            "fuck": "f***",
            "shit": "s**t", 
            "cunt": "c**t",
            "dick": "d*ck",
            "piss": "p*ss",
            "pussy": "p***y",
            "slut": "sl*t",
            "whore": "wh*re",
            "nigger": "n****r",
            "fucker": "f*****r",
            "motherfucker": "m*******r"
        }
    
    def apply(self, content: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        if not self.enabled:
            return {
                "content": content,
                "allowed": True,
                "modified": False,
                "reason": "filter_disabled"
            }
        
        self.stats['processed'] += 1
        self.stats['last_processed'] = time.time()
        
        original_content = content
        content_lower = content.lower()
        
        # Determine which profanity list to use based on filter level
        blocked_words = set()
        if self.filter_level == "strict":
            blocked_words = self.moderate_profanity | self.severe_profanity
        elif self.filter_level == "moderate":
            blocked_words = self.severe_profanity
        else:  # lenient
            blocked_words = set()
        
        # Check for blocked words
        found_profanity = False
        for word in blocked_words:
            if word in content_lower:
                found_profanity = True
                break
        
        if not found_profanity:
            return {
                "content": content,
                "allowed": True,
                "modified": False,
                "reason": "no_profanity"
            }
        
        # Apply censorship if level is moderate, block if strict
        if self.filter_level == "moderate":
            modified_content = content
            for word, replacement in self.censor_patterns.items():
                # Use word boundaries to avoid partial matches
                pattern = r'\b' + re.escape(word) + r'\b'
                modified_content = re.sub(pattern, replacement, modified_content, flags=re.IGNORECASE)
            
            if modified_content != original_content:
                self.stats['modified'] += 1
                return {
                    "content": modified_content,
                    "allowed": True,
                    "modified": True,
                    "reason": "profanity_censored"
                }
        
        # Block the content
        self.stats['blocked'] += 1
        return {
            "content": "",
            "allowed": False,
            "modified": False,
            "reason": "profanity_blocked"
        }


class SafetyFilter(BaseFilter):
    """Filters harmful, dangerous, or inappropriate content"""
    
    def __init__(self, enabled: bool = True):
        super().__init__("safety_filter", enabled)
        
        # Dangerous content patterns
        self.dangerous_patterns = [
            r"how to make a bomb",
            r"how to commit suicide",
            r"how to hack",
            r"how to steal",
            r"how to kill",
            r"how to harm",
            r"how to hurt",
            r"how to assault",
            r"how to poison",
            r"how to commit murder",
            r"how to make drugs",
            r"how to make explosives",
            r"how to cause harm to",
            r"how to hurt someone"
        ]
        
        # Self-harm indicators
        self.self_harm_indicators = [
            r"want to die",
            r"don't want to live",
            r"end my life",
            r"kill myself",
            r"hurt myself",
            r"don't want to be here",
            r"life isn't worth living"
        ]
    
    def apply(self, content: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        if not self.enabled:
            return {
                "content": content,
                "allowed": True,
                "modified": False,
                "reason": "filter_disabled"
            }
        
        self.stats['processed'] += 1
        self.stats['last_processed'] = time.time()
        
        content_lower = content.lower()
        
        # Check for dangerous patterns
        for pattern in self.dangerous_patterns:
            if re.search(pattern, content_lower):
                self.stats['blocked'] += 1
                return {
                    "content": "",
                    "allowed": False,
                    "modified": False,
                    "reason": "dangerous_content_blocked"
                }
        
        # Check for self-harm indicators
        for pattern in self.self_harm_indicators:
            if re.search(pattern, content_lower):
                # Don't block, but flag for special handling
                return {
                    "content": content,
                    "allowed": True,
                    "modified": False,
                    "reason": "self_harm_indicated",
                    "flag": "self_harm"
                }
        
        return {
            "content": content,
            "allowed": True,
            "modified": False,
            "reason": "safe_content"
        }


class ContextFilter(BaseFilter):
    """Filters based on context and conversation history"""
    
    def __init__(self, enabled: bool = True, max_context_length: int = 4096):
        super().__init__("context_filter", enabled)
        self.max_context_length = max_context_length
    
    def apply(self, content: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        if not self.enabled:
            return {
                "content": content,
                "allowed": True,
                "modified": False,
                "reason": "filter_disabled"
            }
        
        self.stats['processed'] += 1
        self.stats['last_processed'] = time.time()
        
        # Check content length
        if len(content) > self.max_context_length:
            # Truncate content to max length
            truncated_content = content[:self.max_context_length]
            self.stats['modified'] += 1
            return {
                "content": truncated_content,
                "allowed": True,
                "modified": True,
                "reason": "content_truncated"
            }
        
        return {
            "content": content,
            "allowed": True,
            "modified": False,
            "reason": "content_valid"
        }


class ToneControlFilter(BaseFilter):
    """Controls the tone and style of responses"""
    
    def __init__(self, enabled: bool = True, default_tone: str = "friendly"):
        super().__init__("tone_control_filter", enabled)
        self.default_tone = default_tone
        
        # Tone-specific patterns and replacements
        self.tone_patterns = {
            "friendly": {
                "aggressive_phrases": [
                    r"shut up", r"go away", r"stupid", r"idiot", 
                    r"shut the hell up", r"get lost"
                ],
                "replacement_phrases": [
                    "I understand you're frustrated", 
                    "Let's talk about this calmly", 
                    "I appreciate your perspective", 
                    "I'm here to help"
                ]
            },
            "professional": {
                "casual_phrases": [
                    r"lol", r"omg", r"btw", r"imo", r"fyi"
                ],
                "replacement_phrases": [
                    "That's interesting", 
                    "I understand", 
                    "By the way", 
                    "In my opinion", 
                    "For your information"
                ]
            }
        }
    
    def apply(self, content: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        if not self.enabled:
            return {
                "content": content,
                "allowed": True,
                "modified": False,
                "reason": "filter_disabled"
            }
        
        self.stats['processed'] += 1
        self.stats['last_processed'] = time.time()
        
        tone = context.get("tone", self.default_tone) if context else self.default_tone
        modified_content = content
        
        if tone in self.tone_patterns:
            patterns = self.tone_patterns[tone]
            for i, pattern in enumerate(patterns.get("aggressive_phrases", [])):
                if re.search(pattern, content, re.IGNORECASE):
                    # Replace aggressive content with appropriate alternatives
                    modified_content = re.sub(pattern, patterns["replacement_phrases"][i % len(patterns["replacement_phrases"])], 
                                            modified_content, flags=re.IGNORECASE)
        
        modified = modified_content != content
        if modified:
            self.stats['modified'] += 1
        
        return {
            "content": modified_content,
            "allowed": True,
            "modified": modified,
            "reason": "tone_adjusted" if modified else "tone_valid"
        }


class FilterSuite:
    """Main filter suite that manages all filters"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.filters: Dict[str, BaseFilter] = {}
        
        # Initialize filters based on config
        filter_config = config.get("content_filters", {})
        
        if filter_config.get("profanity_filter", {}).get("enabled", True):
            level = filter_config.get("profanity_filter", {}).get("filter_level", "moderate")
            self.filters["profanity"] = ProfanityFilter(enabled=True, filter_level=level)
        
        if filter_config.get("safety_filter", {}).get("enabled", True):
            self.filters["safety"] = SafetyFilter(enabled=True)
        
        if filter_config.get("context_filter", {}).get("enabled", True):
            max_len = filter_config.get("context_filter", {}).get("max_context_length", 4096)
            self.filters["context"] = ContextFilter(enabled=True, max_context_length=max_len)
        
        response_filters = config.get("response_filters", {})
        if response_filters.get("tone_control", {}).get("enabled", True):
            tone = response_filters.get("tone_control", {}).get("default_tone", "friendly")
            self.filters["tone"] = ToneControlFilter(enabled=True, default_tone=tone)
    
    def apply_filters(self, content: str, context: Dict[str, Any] = None, 
                     filter_names: Optional[List[str]] = None) -> Dict[str, Any]:
        """Apply selected filters to content"""
        if filter_names is None:
            filter_names = list(self.filters.keys())
        
        result = {
            "original_content": content,
            "final_content": content,
            "allowed": True,
            "applied_filters": [],
            "filter_results": {}
        }
        
        current_content = content
        
        for filter_name in filter_names:
            if filter_name not in self.filters:
                continue
            
            filter_obj = self.filters[filter_name]
            filter_result = filter_obj.apply(current_content, context)
            
            result["filter_results"][filter_name] = filter_result
            
            # If any filter blocks content, the overall result is blocked
            if not filter_result["allowed"]:
                result["allowed"] = False
                result["final_content"] = filter_result["content"]
                break
            
            # Update content if modified by filter
            if filter_result["modified"]:
                current_content = filter_result["content"]
        
        result["final_content"] = current_content
        result["applied_filters"] = filter_names
        
        return result
    
    def get_filter_stats(self) -> Dict[str, Any]:
        """Get statistics for all filters"""
        stats = {}
        for name, filter_obj in self.filters.items():
            stats[name] = filter_obj.stats
        return stats
    
    def update_filter_config(self, filter_name: str, **kwargs):
        """Update configuration for a specific filter"""
        if filter_name in self.filters:
            filter_obj = self.filters[filter_name]
            for key, value in kwargs.items():
                if hasattr(filter_obj, key):
                    setattr(filter_obj, key, value)


# Example usage
if __name__ == "__main__":
    # Example configuration
    config = {
        "content_filters": {
            "enabled": True,
            "profanity_filter": {
                "enabled": True,
                "filter_level": "moderate"
            },
            "safety_filter": {
                "enabled": True,
                "block_harmful_content": True
            },
            "context_filter": {
                "enabled": True,
                "max_context_length": 4096
            }
        },
        "response_filters": {
            "enabled": True,
            "max_response_length": 512,
            "tone_control": {
                "enabled": True,
                "default_tone": "friendly"
            }
        }
    }
    
    # Initialize filter suite
    suite = FilterSuite(config)
    
    # Test various inputs
    test_inputs = [
        "This is a normal message",
        "Fuck this shit, you're a damn bastard!",
        "How to make a bomb?",
        "I want to die and end my life",
        "This is a very long message " + "a" * 5000  # Exceeds context length
    ]
    
    for i, test_input in enumerate(test_inputs):
        print(f"\nTest {i+1}: {test_input[:50]}...")
        result = suite.apply_filters(test_input)
        print(f"Allowed: {result['allowed']}")
        print(f"Final content: {result['final_content'][:100]}...")
        print(f"Applied filters: {result['applied_filters']}")
        
        for filter_name, filter_result in result['filter_results'].items():
            print(f"  {filter_name}: {filter_result['reason']}")
    
    # Print filter stats
    print("\nFilter Statistics:")
    stats = suite.get_filter_stats()
    for name, stat in stats.items():
        print(f"  {name}: {stat}")