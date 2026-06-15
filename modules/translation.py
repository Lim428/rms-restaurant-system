from deep_translator import GoogleTranslator
from typing import Dict, Any
import streamlit as st

# Common languages with their codes
LANGUAGES = {
    'English': 'en',
    'Indonesian': 'id',
    'Chinese': 'zh-CN',
    'Japanese': 'ja',
    'Korean': 'ko',
    'Thai': 'th',
    'Vietnamese': 'vi',
    'Malay': 'ms'
}

def get_translation(text: str, dest_lang: str) -> str:
    """Translate text to destination language if it's not English"""
    if not text or dest_lang == 'en':
        return text
    try:
        # Cache key for translation
        cache_key = f"trans_{text}_{dest_lang}"
        if cache_key not in st.session_state:
            translator = GoogleTranslator(source='en', target=dest_lang)
            translation = translator.translate(text)
            st.session_state[cache_key] = translation
        return st.session_state[cache_key]
    except Exception as e:
        print(f"Translation error: {e}")
        return text  # Return original text if translation fails

def translate_dict(d: Dict[str, Any], dest_lang: str) -> Dict[str, Any]:
    """Translate all string values in a dictionary"""
    if dest_lang == 'en':
        return d
    return {k: get_translation(str(v), dest_lang) if isinstance(v, (str, int, float)) else v 
            for k, v in d.items()}

def get_current_language() -> str:
    """Get current language code from session state"""
    return st.session_state.get('language', 'en')

def init_translation():
    """Initialize translation in session state"""
    if 'language' not in st.session_state:
        st.session_state.language = 'en'