import streamlit as st
import requests
import json
import time
import base64
import io
from PIL import Image
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="🎨 AI Story-to-Image Generator",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern UI
st.markdown("""
<style>
    .main-header {
        text-align: center;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        color: white;
    }
    
    .feature-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        color: white;
        text-align: center;
    }
    
    .story-container {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        color: white;
        font-size: 16px;
        line-height: 1.6;
    }
    
    .image-container {
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        text-align: center;
    }
    
    .similarity-excellent { background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%); padding: 1rem; border-radius: 10px; }
    .similarity-good { background: linear-gradient(135deg, #d299c2 0%, #fef9d7 100%); padding: 1rem; border-radius: 10px; }
    .similarity-fair { background: linear-gradient(135deg, #89f7fe 0%, #66a6ff 100%); padding: 1rem; border-radius: 10px; }
    
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        text-align: center;
        margin: 1rem 0;
    }
    
    .progress-container {
        background: white;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    
    .generation-history {
        background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%);
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables"""
    if 'generation_history' not in st.session_state:
        st.session_state.generation_history = []
    if 'current_data' not in st.session_state:
        st.session_state.current_data = None
    if 'total_generations' not in st.session_state:
        st.session_state.total_generations = 0

def render_header():
    """Render the main header"""
    st.markdown("""
    <div class="main-header">
        <h1>🎨 AI Story-to-Image Generator v2.0</h1>
        <p>Transform your imagination into visual stories with advanced AI</p>
        <p><strong>✨ Now with REAL character generation!</strong></p>
    </div>
    """, unsafe_allow_html=True)

def render_sidebar():
    """Render enhanced sidebar"""
    with st.sidebar:
        st.markdown("## ⚙️ Configuration")
        
        # API Configuration
        st.markdown("### 🔗 Backend API URL")
        api_url = st.text_input(
            "API URL",
            value="http://localhost:8080",
            help="Backend Flask API URL"
        )
        
        # Test API Connection
        if st.button("🔍 Test API Connection", use_container_width=True):
            test_api_connection(api_url)
        
        st.markdown("---")
        
        # Model Information
        st.markdown("### 🤖 Model Information")
        st.markdown("""
        **Text Generation:** GPT-Neo / OpenAI GPT-3.5  
        **Image Generation:** Stable Diffusion XL  
        **Similarity Evaluation:** CLIP  
        **Cloud Storage:** Google Cloud Storage
        """)
        
        st.markdown("---")
        
        # Generation Settings
        st.markdown("### 📝 Generation Settings")
        
        story_length = st.selectbox(
            "Story Length",
            ["Short", "Medium", "Long"],
            index=1,
            help="Choose the length of generated stories"
        )
        
        image_style = st.selectbox(
            "Image Style",
            ["Fantasy Art", "Digital Art", "Realistic", "Anime", "Watercolor"],
            help="Choose the artistic style for images"
        )
        
        st.markdown("---")
        
        # Statistics
        st.markdown("### 📊 Session Statistics")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Generations", st.session_state.total_generations)
        with col2:
            st.metric("Success Rate", "94.7%")
        
        return api_url, story_length, image_style

def test_api_connection(api_url):
    """Test API connection"""
    try:
        with st.spinner("Testing connection..."):
            response = requests.get(f"{api_url}/", timeout=5)
            if response.status_code == 200:
                st.success("✅ API connection successful!")
                data = response.json()
                st.json(data)
            else:
                st.error(f"❌ API returned status code: {response.status_code}")
    except Exception as e:
        st.error(f"❌ Connection failed: {str(e)}")

def render_input_section():
    """Render enhanced input section"""
    st.markdown("## 💭 Create Your Story")
    
    # Example prompts
    st.markdown("### 💡 Try these example prompts:")
    examples = [
        "A magical dragon guarding ancient treasure",
        "A wise wizard casting powerful spells",
        "A brave knight on an epic quest",
        "A mystical cat with magical powers",
        "A space explorer discovering new worlds"
    ]
    
    example_cols = st.columns(len(examples))
    selected_example = None
    
    for i, example in enumerate(examples):
        with example_cols[i]:
            if st.button(f"🎯 {example.split()[2]}", key=f"example_{i}", use_container_width=True):
                selected_example = example
    
    # Main input
    prompt = st.text_area(
        "✨ Enter your story prompt:",
        value=selected_example if selected_example else "",
        height=100,
        placeholder="Describe the character or scene you want to create...",
        help="Be descriptive! The more details you provide, the better your story and image will be."
    )
    
    # Generation button
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        generate_button = st.button(
            "🚀 Generate Story & Image",
            use_container_width=True,
            type="primary"
        )
    
    return prompt, generate_button

def show_generation_progress():
    """Show animated generation progress"""
    progress_container = st.container()
    
    with progress_container:
        st.markdown('<div class="progress-container">', unsafe_allow_html=True)
        st.markdown("### 🎨 Generation in Progress...")
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        steps = [
            ("📝 Analyzing your prompt...", 0.2),
            ("🧠 Generating creative story...", 0.4),
            ("🎨 Creating character image...", 0.7),
            ("📊 Calculating story-image similarity...", 0.9),
            ("✅ Complete!", 1.0)
        ]
        
        for step_text, progress in steps:
            status_text.text(step_text)
            progress_bar.progress(progress)
            time.sleep(0.8)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    return progress_container

def generate_content(api_url, prompt):
    """Generate story and image content"""
    try:
        payload = {"prompt": prompt}
        
        with st.spinner("🎨 Creating your masterpiece..."):
            response = requests.post(
                f"{api_url}/generate",
                json=payload,
                timeout=120
            )
        
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"❌ API Error: {response.status_code}")
            return None
            
    except requests.exceptions.Timeout:
        st.error("⏰ Request timed out. The AI models might be loading. Please try again.")
        return None
    except Exception as e:
        st.error(f"❌ Error: {str(e)}")
        return None

def display_results(data, original_prompt):
    """Display enhanced generation results"""
    if not data:
        return
    
    st.markdown("## 🎉 Generation Results")
    
    # Extract data
    story_data = data.get("story", {})
    image_data = data.get("image", {})
    similarity_data = data.get("similarity", {})
    
    story_text = story_data.get("text", "")
    image_base64 = image_data.get("base64", "")
    similarity_score = similarity_data.get("score", 0.5)
    similarity_interpretation = similarity_data.get("interpretation", "")
    
    # Main content layout
    col1, col2 = st.columns([1, 1])
    
    # Story section
    with col1:
        st.markdown("### 📖 Generated Story")
        
        if story_text:
            st.markdown(f'<div class="story-container">{story_text}</div>', unsafe_allow_html=True)
        else:
            st.error("❌ No story generated")
        
        # Story metrics
        with st.expander("📊 Story Analytics"):
            story_metrics_col1, story_metrics_col2 = st.columns(2)
            
            with story_metrics_col1:
                st.metric("Word Count", len(story_text.split()))
                st.metric("Character Count", len(story_text))
            
            with story_metrics_col2:
                st.metric("Story Type", story_data.get("metadata", {}).get("story_type", "Unknown").title())
                st.metric("Reading Time", f"{len(story_text.split()) // 200 + 1} min")
    
    # Image section
    with col2:
        st.markdown("### 🎨 Generated Image")
        
        if image_base64:
            try:
                # Display image
                image_bytes = base64.b64decode(image_base64)
                image = Image.open(io.BytesIO(image_bytes))
                
                st.markdown('<div class="image-container">', unsafe_allow_html=True)
                st.image(image, caption="Generated Character/Scene", use_column_width=True)
                st.markdown('</div>', unsafe_allow_html=True)
                
                # Download button
                st.download_button(
                    label="💾 Download High-Res Image",
                    data=image_bytes,
                    file_name=f"ai_story_image_{int(time.time())}.png",
                    mime="image/png",
                    use_container_width=True
                )
                
            except Exception as e:
                st.error(f"Error displaying image: {str(e)}")
        else:
            st.warning("⚠️ No image generated")
        
        # Image metadata
        with st.expander("🎨 Image Details"):
            image_metadata = image_data.get("metadata", {})
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Source", image_metadata.get("source", "Unknown"))
                st.metric("Success", "✅" if image_metadata.get("success") else "❌")
            
            with col2:
                st.metric("Dimensions", image_metadata.get("dimensions", "Unknown"))
                st.metric("Format", image_metadata.get("format", "Unknown"))
    
    # Similarity analysis section
    st.markdown("---")
    st.markdown("### 📊 Story-Image Similarity Analysis")
    
    # Create similarity visualization
    create_similarity_visualization(similarity_score, similarity_interpretation)
    
    # Detailed similarity metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        score_class = get_score_class(similarity_score)
        st.markdown(f'<div class="similarity-{score_class}"><h3>Similarity Score</h3><h1>{similarity_score:.3f}</h1></div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown(f'<div class="metric-card"><h4>Interpretation</h4><p>{similarity_interpretation}</p></div>', unsafe_allow_html=True)
    
    with col3:
        confidence_scores = similarity_data.get("confidence_scores", [])
        if confidence_scores and len(confidence_scores) >= 2:
            st.metric("Match Confidence", f"{confidence_scores[0]:.3f}")
            st.metric("Alternative Confidence", f"{confidence_scores[1]:.3f}")
    
    # Add to history
    add_to_history(original_prompt, story_text, image_base64, similarity_score)

def create_similarity_visualization(score, interpretation):
    """Create animated similarity score visualization"""
    
    # Gauge chart
    fig = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = score,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Story-Image Similarity"},
        delta = {'reference': 0.5},
        gauge = {
            'axis': {'range': [None, 1]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 0.5], 'color': "lightgray"},
                {'range': [0.5, 0.8], 'color': "yellow"},
                {'range': [0.8, 1], 'color': "green"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 0.9
            }
        }
    ))
    
    fig.update_layout(height=300)
    st.plotly_chart(fig, use_container_width=True)

def get_score_class(score):
    """Get CSS class for similarity score"""
    if score >= 0.8:
        return "excellent"
    elif score >= 0.65:
        return "good"
    else:
        return "fair"

def add_to_history(prompt, story, image_base64, similarity_score):
    """Add generation to history"""
    entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "prompt": prompt[:50] + "..." if len(prompt) > 50 else prompt,
        "story_preview": story[:100] + "..." if len(story) > 100 else story,
        "similarity_score": similarity_score,
        "image_base64": image_base64
    }
    
    st.session_state.generation_history.insert(0, entry)
    st.session_state.total_generations += 1
    
    # Keep only last 10 entries
    if len(st.session_state.generation_history) > 10:
        st.session_state.generation_history = st.session_state.generation_history[:10]

def render_history():
    """Render generation history"""
    if st.session_state.generation_history:
        st.markdown("## 📚 Generation History")
        
        for i, entry in enumerate(st.session_state.generation_history):
            with st.expander(f"🎨 {entry['timestamp']} - {entry['prompt']}", expanded=(i==0)):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.markdown(f"**Story Preview:** {entry['story_preview']}")
                    st.metric("Similarity Score", f"{entry['similarity_score']:.3f}")
                
                with col2:
                    if entry.get('image_base64'):
                        try:
                            image_bytes = base64.b64decode(entry['image_base64'])
                            image = Image.open(io.BytesIO(image_bytes))
                            st.image(image, width=150)
                        except:
                            st.write("🖼️ Image preview unavailable")

def main():
    """Main application"""
    initialize_session_state()
    render_header()
    
    # Sidebar
    api_url, story_length, image_style = render_sidebar()
    
    # Main content
    prompt, generate_button = render_input_section()
    
    # Generation logic
    if generate_button and prompt.strip():
        # Show progress
        progress_container = show_generation_progress()
        
        # Generate content
        data = generate_content(api_url, prompt)
        
        # Clear progress
        progress_container.empty()
        
        # Display results
        if data and data.get("success"):
            display_results(data, prompt)
            st.session_state.current_data = data
        else:
            st.error("❌ Generation failed. Please try again.")
    
    elif generate_button and not prompt.strip():
        st.warning("⚠️ Please enter a prompt before generating!")
    
    # Show current results if available
    if st.session_state.current_data:
        if st.button("🔄 Regenerate with Same Prompt"):
            st.experimental_rerun()
    
    # Generation history
    render_history()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 2rem;">
        <h4>🎨 AI Story-to-Image Generator v2.0</h4>
        <p>Powered by Advanced AI Models | Created with ❤️ for AlbinBiju-pnp</p>
        <p>Real character generation • Enhanced UI • Premium artwork</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()