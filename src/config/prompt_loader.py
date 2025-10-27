from pathlib import Path

class PromptLoader:    
    def __init__(self, prompts_dir: str = "prompts"):
        self.prompts_dir = Path(prompts_dir)
        if not self.prompts_dir.is_absolute():
            # Si es relativo, hacerlo relativo al directorio del proyecto
            project_root = Path(__file__).parent.parent.parent
            self.prompts_dir = project_root / prompts_dir
    
    def load(self, prompt_name: str) -> str:
        prompt_path = self.prompts_dir / f"{prompt_name}.txt"
        
        if not prompt_path.exists():
            raise FileNotFoundError(f"Prompt no encontrado: {prompt_path}")
        
        with open(prompt_path, 'r', encoding='utf-8') as f:
            return f.read().strip()
    
    def load_template(self, prompt_name: str, **kwargs) -> str:
        prompt = self.load(prompt_name)
        return prompt.format(**kwargs)

prompt_loader = PromptLoader()
