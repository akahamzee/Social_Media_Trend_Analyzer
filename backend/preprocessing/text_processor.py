"""
Text Processor for NLP preprocessing.

Handles tokenization, stopword removal, lemmatization, and text cleaning.
"""

import re
from typing import List, Optional, Set
from dataclasses import dataclass


@dataclass
class ProcessedText:
    """Result of text preprocessing."""
    original: str
    cleaned: str
    tokens: List[str]
    lemmas: List[str]
    hashtags: List[str]
    mentions: List[str]
    urls: List[str]


class TextProcessor:
    """
    NLP text processor for social media content.
    
    Performs:
    - Lowercasing
    - URL removal
    - Tokenization
    - Stopword removal
    - Lemmatization (simplified without spacy dependency)
    """
    
    # Common English stopwords
    STOPWORDS: Set[str] = {
        'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you',
        "you're", "you've", "you'll", "you'd", 'your', 'yours', 'yourself',
        'yourselves', 'he', 'him', 'his', 'himself', 'she', "she's", 'her',
        'hers', 'herself', 'it', "it's", 'its', 'itself', 'they', 'them',
        'their', 'theirs', 'themselves', 'what', 'which', 'who', 'whom',
        'this', 'that', "that'll", 'these', 'those', 'am', 'is', 'are',
        'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'having',
        'do', 'does', 'did', 'doing', 'a', 'an', 'the', 'and', 'but', 'if',
        'or', 'because', 'as', 'until', 'while', 'of', 'at', 'by', 'for',
        'with', 'about', 'against', 'between', 'into', 'through', 'during',
        'before', 'after', 'above', 'below', 'to', 'from', 'up', 'down',
        'in', 'out', 'on', 'off', 'over', 'under', 'again', 'further',
        'then', 'once', 'here', 'there', 'when', 'where', 'why', 'how',
        'all', 'each', 'few', 'more', 'most', 'other', 'some', 'such',
        'no', 'nor', 'not', 'only', 'own', 'same', 'so', 'than', 'too',
        'very', 's', 't', 'can', 'will', 'just', 'don', "don't", 'should',
        "should've", 'now', 'd', 'll', 'm', 'o', 're', 've', 'y', 'ain',
        'aren', "aren't", 'couldn', "couldn't", 'didn', "didn't", 'doesn',
        "doesn't", 'hadn', "hadn't", 'hasn', "hasn't", 'haven', "haven't",
        'isn', "isn't", 'ma', 'mightn', "mightn't", 'mustn', "mustn't",
        'needn', "needn't", 'shan', "shan't", 'shouldn', "shouldn't",
        'wasn', "wasn't", 'weren', "weren't", 'won', "won't", 'wouldn',
        "wouldn't", 'rt', 'via', 'would', 'could', 'also', 'get', 'got',
        'like', 'really', 'even', 'much', 'still', 'back', 'going',
    }
    
    # Simple lemmatization rules
    LEMMA_RULES = {
        'running': 'run', 'walked': 'walk', 'walking': 'walk',
        'feeling': 'feel', 'feels': 'feel', 'felt': 'feel',
        'loving': 'love', 'loved': 'love', 'loves': 'love',
        'hating': 'hate', 'hated': 'hate', 'hates': 'hate',
        'working': 'work', 'worked': 'work', 'works': 'work',
        'happening': 'happen', 'happened': 'happen', 'happens': 'happen',
        'thinking': 'think', 'thought': 'think', 'thinks': 'think',
        'saying': 'say', 'said': 'say', 'says': 'say',
        'going': 'go', 'went': 'go', 'goes': 'go', 'gone': 'go',
        'being': 'be', 'been': 'be',
        'having': 'have', 'had': 'have', 'has': 'have',
        'doing': 'do', 'did': 'do', 'does': 'do', 'done': 'do',
        'making': 'make', 'made': 'make', 'makes': 'make',
        'getting': 'get', 'got': 'get', 'gets': 'get',
        'seeing': 'see', 'saw': 'see', 'sees': 'see', 'seen': 'see',
        'taking': 'take', 'took': 'take', 'takes': 'take', 'taken': 'take',
        'coming': 'come', 'came': 'come', 'comes': 'come',
        'knowing': 'know', 'knew': 'know', 'knows': 'know', 'known': 'know',
        'giving': 'give', 'gave': 'give', 'gives': 'give', 'given': 'give',
        'finding': 'find', 'found': 'find', 'finds': 'find',
        'telling': 'tell', 'told': 'tell', 'tells': 'tell',
        'becoming': 'become', 'became': 'become', 'becomes': 'become',
        'leaving': 'leave', 'left': 'leave', 'leaves': 'leave',
        'putting': 'put', 'puts': 'put',
        'keeping': 'keep', 'kept': 'keep', 'keeps': 'keep',
        'letting': 'let', 'lets': 'let',
        'beginning': 'begin', 'began': 'begin', 'begins': 'begin', 'begun': 'begin',
        'seeming': 'seem', 'seemed': 'seem', 'seems': 'seem',
        'helping': 'help', 'helped': 'help', 'helps': 'help',
        'showing': 'show', 'showed': 'show', 'shows': 'show', 'shown': 'show',
        'hearing': 'hear', 'heard': 'hear', 'hears': 'hear',
        'playing': 'play', 'played': 'play', 'plays': 'play',
        'running': 'run', 'ran': 'run', 'runs': 'run',
        'moving': 'move', 'moved': 'move', 'moves': 'move',
        'living': 'live', 'lived': 'live', 'lives': 'live',
        'believing': 'believe', 'believed': 'believe', 'believes': 'believe',
        'bringing': 'bring', 'brought': 'bring', 'brings': 'bring',
        'writing': 'write', 'wrote': 'write', 'writes': 'write', 'written': 'write',
        'sitting': 'sit', 'sat': 'sit', 'sits': 'sit',
        'standing': 'stand', 'stood': 'stand', 'stands': 'stand',
        'losing': 'lose', 'lost': 'lose', 'loses': 'lose',
        'paying': 'pay', 'paid': 'pay', 'pays': 'pay',
        'meeting': 'meet', 'met': 'meet', 'meets': 'meet',
        'including': 'include', 'included': 'include', 'includes': 'include',
        'continuing': 'continue', 'continued': 'continue', 'continues': 'continue',
        'setting': 'set', 'sets': 'set',
        'learning': 'learn', 'learned': 'learn', 'learns': 'learn',
        'changing': 'change', 'changed': 'change', 'changes': 'change',
        'leading': 'lead', 'led': 'lead', 'leads': 'lead',
        'understanding': 'understand', 'understood': 'understand', 'understands': 'understand',
        'watching': 'watch', 'watched': 'watch', 'watches': 'watch',
        'following': 'follow', 'followed': 'follow', 'follows': 'follow',
        'stopping': 'stop', 'stopped': 'stop', 'stops': 'stop',
        'creating': 'create', 'created': 'create', 'creates': 'create',
        'speaking': 'speak', 'spoke': 'speak', 'speaks': 'speak', 'spoken': 'speak',
        'reading': 'read', 'reads': 'read',
        'allowing': 'allow', 'allowed': 'allow', 'allows': 'allow',
        'adding': 'add', 'added': 'add', 'adds': 'add',
        'spending': 'spend', 'spent': 'spend', 'spends': 'spend',
        'growing': 'grow', 'grew': 'grow', 'grows': 'grow', 'grown': 'grow',
        'opening': 'open', 'opened': 'open', 'opens': 'open',
        'walking': 'walk', 'walked': 'walk', 'walks': 'walk',
        'winning': 'win', 'won': 'win', 'wins': 'win',
        'offering': 'offer', 'offered': 'offer', 'offers': 'offer',
        'remembering': 'remember', 'remembered': 'remember', 'remembers': 'remember',
        'considering': 'consider', 'considered': 'consider', 'considers': 'consider',
        'appearing': 'appear', 'appeared': 'appear', 'appears': 'appear',
        'buying': 'buy', 'bought': 'buy', 'buys': 'buy',
        'waiting': 'wait', 'waited': 'wait', 'waits': 'wait',
        'serving': 'serve', 'served': 'serve', 'serves': 'serve',
        'dying': 'die', 'died': 'die', 'dies': 'die',
        'sending': 'send', 'sent': 'send', 'sends': 'send',
        'expecting': 'expect', 'expected': 'expect', 'expects': 'expect',
        'building': 'build', 'built': 'build', 'builds': 'build',
        'staying': 'stay', 'stayed': 'stay', 'stays': 'stay',
        'falling': 'fall', 'fell': 'fall', 'falls': 'fall', 'fallen': 'fall',
        'cutting': 'cut', 'cuts': 'cut',
        'reaching': 'reach', 'reached': 'reach', 'reaches': 'reach',
        'killing': 'kill', 'killed': 'kill', 'kills': 'kill',
        'remaining': 'remain', 'remained': 'remain', 'remains': 'remain',
        'suggesting': 'suggest', 'suggested': 'suggest', 'suggests': 'suggest',
        'raising': 'raise', 'raised': 'raise', 'raises': 'raise',
        'passing': 'pass', 'passed': 'pass', 'passes': 'pass',
        'selling': 'sell', 'sold': 'sell', 'sells': 'sell',
        'requiring': 'require', 'required': 'require', 'requires': 'require',
        'reporting': 'report', 'reported': 'report', 'reports': 'report',
        'deciding': 'decide', 'decided': 'decide', 'decides': 'decide',
        'pulling': 'pull', 'pulled': 'pull', 'pulls': 'pull',
    }
    
    # URL pattern
    URL_PATTERN = re.compile(
        r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
    )
    
    # Hashtag pattern
    HASHTAG_PATTERN = re.compile(r'#\w+')
    
    # Mention pattern
    MENTION_PATTERN = re.compile(r'@\w+')
    
    def __init__(self, remove_stopwords: bool = True, 
                 lowercase: bool = True,
                 lemmatize: bool = True):
        """
        Initialize text processor.
        
        Args:
            remove_stopwords: Whether to remove stopwords
            lowercase: Whether to lowercase text
            lemmatize: Whether to apply lemmatization
        """
        self.remove_stopwords = remove_stopwords
        self.lowercase = lowercase
        self.lemmatize = lemmatize
    
    def extract_urls(self, text: str) -> List[str]:
        """Extract URLs from text."""
        return self.URL_PATTERN.findall(text)
    
    def extract_hashtags(self, text: str) -> List[str]:
        """Extract hashtags from text."""
        return self.HASHTAG_PATTERN.findall(text)
    
    def extract_mentions(self, text: str) -> List[str]:
        """Extract @mentions from text."""
        return self.MENTION_PATTERN.findall(text)
    
    def clean_text(self, text: str) -> str:
        """Clean text by removing URLs, mentions, and special characters."""
        # Remove URLs
        cleaned = self.URL_PATTERN.sub('', text)
        
        # Keep hashtags but remove the # symbol for processing
        # (we extract them separately)
        
        # Remove mentions
        cleaned = self.MENTION_PATTERN.sub('', cleaned)
        
        # Remove special characters except apostrophes
        cleaned = re.sub(r"[^\w\s'#]", ' ', cleaned)
        
        # Remove extra whitespace
        cleaned = ' '.join(cleaned.split())
        
        return cleaned
    
    def tokenize(self, text: str) -> List[str]:
        """Tokenize text into words."""
        # Simple whitespace tokenization
        tokens = text.split()
        
        # Filter out empty tokens and very short tokens
        tokens = [t for t in tokens if len(t) > 1]
        
        return tokens
    
    def apply_lemmatization(self, token: str) -> str:
        """Apply simplified lemmatization to a token."""
        lower_token = token.lower()
        
        # Check dictionary first
        if lower_token in self.LEMMA_RULES:
            return self.LEMMA_RULES[lower_token]
        
        # Apply suffix rules
        if lower_token.endswith('ing') and len(lower_token) > 4:
            # running -> run, walking -> walk
            base = lower_token[:-3]
            if lower_token[-4] == lower_token[-5]:  # running
                base = lower_token[:-4]
            return base
        
        if lower_token.endswith('ed') and len(lower_token) > 3:
            return lower_token[:-2]
        
        if lower_token.endswith('s') and not lower_token.endswith('ss') and len(lower_token) > 2:
            if lower_token.endswith('ies'):
                return lower_token[:-3] + 'y'
            elif lower_token.endswith('es') and len(lower_token) > 3:
                return lower_token[:-2]
            else:
                return lower_token[:-1]
        
        return lower_token
    
    def process(self, text: str) -> ProcessedText:
        """
        Full preprocessing pipeline.
        
        Args:
            text: Raw text to process
            
        Returns:
            ProcessedText with all preprocessing results
        """
        # Extract before cleaning
        urls = self.extract_urls(text)
        hashtags = self.extract_hashtags(text)
        mentions = self.extract_mentions(text)
        
        # Clean text
        cleaned = self.clean_text(text)
        
        # Lowercase if enabled
        if self.lowercase:
            cleaned = cleaned.lower()
        
        # Tokenize
        tokens = self.tokenize(cleaned)
        
        # Remove stopwords if enabled
        if self.remove_stopwords:
            tokens = [t for t in tokens if t.lower() not in self.STOPWORDS]
        
        # Lemmatize if enabled
        lemmas = tokens
        if self.lemmatize:
            lemmas = [self.apply_lemmatization(t) for t in tokens]
        
        return ProcessedText(
            original=text,
            cleaned=cleaned,
            tokens=tokens,
            lemmas=lemmas,
            hashtags=hashtags,
            mentions=mentions,
            urls=urls
        )
    
    def process_batch(self, texts: List[str]) -> List[ProcessedText]:
        """Process multiple texts."""
        return [self.process(text) for text in texts]
