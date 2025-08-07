"""
Streamlit UI for the GenAI application.

This module provides a simple web interface for testing the GenAI application.
"""

import streamlit as st
import requests
import json
from typing import Dict, Any, List
import time

# Configuration
API_BASE_URL = "http://localhost:8000/api/v1"


def main():
    """Main Streamlit application."""
    st.set_page_config(
        page_title="GenAI Project Template",
        page_icon="🤖",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("🤖 GenAI Project Template")
    st.markdown("A robust and modular GenAI application template")
    
    # Sidebar
    with st.sidebar:
        st.header("Navigation")
        page = st.selectbox(
            "Choose a page",
            ["Text Generation", "Providers", "Templates", "System Status"]
        )
        
        st.header("Settings")
        api_url = st.text_input("API Base URL", value=API_BASE_URL)
        
        if st.button("Test Connection"):
            test_connection(api_url)
    
    # Main content
    if page == "Text Generation":
        text_generation_page(api_url)
    elif page == "Providers":
        providers_page(api_url)
    elif page == "Templates":
        templates_page(api_url)
    elif page == "System Status":
        system_status_page(api_url)


def test_connection(api_url: str):
    """Test connection to the API."""
    try:
        response = requests.get(f"{api_url}/status", timeout=5)
        if response.status_code == 200:
            st.success("✅ API connection successful!")
        else:
            st.error(f"❌ API connection failed: {response.status_code}")
    except Exception as e:
        st.error(f"❌ API connection failed: {str(e)}")


def text_generation_page(api_url: str):
    """Text generation page."""
    st.header("Text Generation")
    
    # Provider selection
    providers = get_providers(api_url)
    if providers:
        provider_names = [p["name"] for p in providers if p["available"]]
        selected_provider = st.selectbox("Select Provider", provider_names)
        
        # Get models for selected provider
        provider_info = next(p for p in providers if p["name"] == selected_provider)
        models = provider_info["models"]
        selected_model = st.selectbox("Select Model", models)
    else:
        st.error("No providers available")
        return
    
    # Generation parameters
    col1, col2 = st.columns(2)
    
    with col1:
        max_tokens = st.number_input("Max Tokens", min_value=1, max_value=4096, value=100)
        temperature = st.slider("Temperature", min_value=0.0, max_value=2.0, value=0.7, step=0.1)
    
    with col2:
        top_p = st.slider("Top P", min_value=0.0, max_value=1.0, value=1.0, step=0.1)
        stream = st.checkbox("Stream Response", value=False)
    
    # Prompt input
    prompt = st.text_area("Enter your prompt", height=150)
    
    if st.button("Generate", type="primary"):
        if prompt.strip():
            generate_text(api_url, prompt, selected_provider, selected_model, 
                         max_tokens, temperature, top_p, stream)
        else:
            st.warning("Please enter a prompt")


def generate_text(api_url: str, prompt: str, provider: str, model: str, 
                 max_tokens: int, temperature: float, top_p: float, stream: bool):
    """Generate text using the API."""
    try:
        payload = {
            "prompt": prompt,
            "provider": provider,
            "model": model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "top_p": top_p,
            "stream": stream
        }
        
        with st.spinner("Generating text..."):
            response = requests.post(f"{api_url}/generate", json=payload, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                
                st.success("✅ Generation completed!")
                
                # Display result
                st.subheader("Generated Text")
                st.write(result["content"])
                
                # Display metadata
                with st.expander("Response Details"):
                    st.json(result)
            else:
                st.error(f"❌ Generation failed: {response.text}")
                
    except Exception as e:
        st.error(f"❌ Generation failed: {str(e)}")


def providers_page(api_url: str):
    """Providers page."""
    st.header("LLM Providers")
    
    if st.button("Refresh Providers"):
        st.rerun()
    
    providers = get_providers(api_url)
    
    if providers:
        for provider in providers:
            with st.expander(f"{provider['name']} ({'✅ Available' if provider['available'] else '❌ Unavailable'})"):
                st.write(f"**Models:** {', '.join(provider['models'])}")
                
                if st.button(f"Test {provider['name']}", key=f"test_{provider['name']}"):
                    test_provider(api_url, provider['name'])
    else:
        st.error("Failed to load providers")


def test_provider(api_url: str, provider_name: str):
    """Test a specific provider."""
    try:
        test_prompt = "Hello, this is a test message."
        payload = {
            "prompt": test_prompt,
            "provider": provider_name,
            "max_tokens": 10,
            "temperature": 0.0
        }
        
        with st.spinner(f"Testing {provider_name}..."):
            response = requests.post(f"{api_url}/generate", json=payload, timeout=10)
            
            if response.status_code == 200:
                st.success(f"✅ {provider_name} test successful!")
            else:
                st.error(f"❌ {provider_name} test failed: {response.text}")
                
    except Exception as e:
        st.error(f"❌ {provider_name} test failed: {str(e)}")


def templates_page(api_url: str):
    """Templates page."""
    st.header("Prompt Templates")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Available Templates")
        templates = get_templates(api_url)
        
        if templates:
            for template in templates:
                with st.expander(f"{template['name']} ({len(template['variables'])} variables)"):
                    if template['description']:
                        st.write(f"**Description:** {template['description']}")
                    
                    st.write(f"**Variables:** {', '.join(template['variables'])}")
                    
                    if st.button(f"Render {template['name']}", key=f"render_{template['name']}"):
                        render_template_ui(api_url, template)
        else:
            st.info("No templates available")
    
    with col2:
        st.subheader("Create Template")
        
        template_name = st.text_input("Template Name")
        template_content = st.text_area("Template Content", height=200)
        template_description = st.text_input("Description (optional)")
        
        if st.button("Create Template"):
            if template_name and template_content:
                create_template(api_url, template_name, template_content, template_description)
            else:
                st.warning("Please provide template name and content")


def render_template_ui(api_url: str, template: Dict[str, Any]):
    """Render a template with user input."""
    st.subheader(f"Render: {template['name']}")
    
    # Get template details
    template_details = get_template_details(api_url, template['name'])
    
    if template_details:
        # Create input fields for variables
        variables = {}
        for var in template['variables']:
            variables[var] = st.text_input(f"Variable: {var}", key=f"var_{var}")
        
        if st.button("Render Template"):
            if all(variables.values()):
                render_template(api_url, template['name'], variables)
            else:
                st.warning("Please fill in all variables")


def system_status_page(api_url: str):
    """System status page."""
    st.header("System Status")
    
    if st.button("Refresh Status"):
        st.rerun()
    
    status = get_system_status(api_url)
    
    if status:
        # Overall status
        status_color = "green" if status["status"] == "healthy" else "red"
        st.markdown(f"**Status:** :{status_color}[{status['status'].upper()}]")
        
        # Providers status
        st.subheader("Providers")
        for provider_name, provider_info in status["providers"].items():
            available = "✅" if provider_info["available"] else "❌"
            st.write(f"{available} **{provider_name}** - {len(provider_info['models'])} models")
        
        # Templates count
        st.subheader("Templates")
        st.write(f"📝 **{status['templates']}** templates available")
        
        # Environment
        st.subheader("Environment")
        st.write(f"🌍 **{status['environment']}**")
        
        # Raw status data
        with st.expander("Raw Status Data"):
            st.json(status)
    else:
        st.error("Failed to load system status")


# API helper functions
def get_providers(api_url: str) -> List[Dict[str, Any]]:
    """Get list of providers from API."""
    try:
        response = requests.get(f"{api_url}/providers", timeout=5)
        if response.status_code == 200:
            return response.json()
        return []
    except Exception:
        return []


def get_templates(api_url: str) -> List[Dict[str, Any]]:
    """Get list of templates from API."""
    try:
        response = requests.get(f"{api_url}/templates", timeout=5)
        if response.status_code == 200:
            return response.json()
        return []
    except Exception:
        return []


def get_template_details(api_url: str, template_name: str) -> Dict[str, Any]:
    """Get template details from API."""
    try:
        response = requests.get(f"{api_url}/templates/{template_name}", timeout=5)
        if response.status_code == 200:
            return response.json()
        return {}
    except Exception:
        return {}


def render_template(api_url: str, template_name: str, variables: Dict[str, Any]):
    """Render a template using the API."""
    try:
        response = requests.post(f"{api_url}/templates/{template_name}/render", 
                               json=variables, timeout=5)
        
        if response.status_code == 200:
            result = response.json()
            st.success("✅ Template rendered successfully!")
            st.text_area("Rendered Template", result["rendered"], height=200)
        else:
            st.error(f"❌ Template rendering failed: {response.text}")
            
    except Exception as e:
        st.error(f"❌ Template rendering failed: {str(e)}")


def create_template(api_url: str, name: str, content: str, description: str = None):
    """Create a new template using the API."""
    try:
        params = {"name": name, "content": content}
        if description:
            params["description"] = description
            
        response = requests.post(f"{api_url}/templates", params=params, timeout=5)
        
        if response.status_code == 200:
            st.success("✅ Template created successfully!")
            st.rerun()
        else:
            st.error(f"❌ Template creation failed: {response.text}")
            
    except Exception as e:
        st.error(f"❌ Template creation failed: {str(e)}")


def get_system_status(api_url: str) -> Dict[str, Any]:
    """Get system status from API."""
    try:
        response = requests.get(f"{api_url}/status", timeout=5)
        if response.status_code == 200:
            return response.json()
        return {}
    except Exception:
        return {}


if __name__ == "__main__":
    main() 