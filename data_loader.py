import os
import json
from dataclasses import dataclass
from typing import List, Tuple, Optional

@dataclass
class StoryData:
    story_id: str
    narrative_text: str
    backstory_text: str
    label: Optional[int] = None

class DataLoader:
    def __init__(self, data_dir: str):
        self.data_dir = data_dir

    def load_story(self, story_id: str) -> StoryData:
        story_path = os.path.join(self.data_dir, f"story_{story_id}")
        
        narrative_path = os.path.join(story_path, "narrative.txt")
        backstory_path = os.path.join(story_path, "backstory.txt")
        label_path = os.path.join(story_path, "label.json")

        if not os.path.exists(narrative_path) or not os.path.exists(backstory_path):
            raise FileNotFoundError(f"Missing files for story {story_id}")

        with open(narrative_path, "r", encoding="utf-8") as f:
            narrative_text = f.read()

        with open(backstory_path, "r", encoding="utf-8") as f:
            backstory_text = f.read()

        label = None
        if os.path.exists(label_path):
            with open(label_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                label = data.get("label")

        return StoryData(story_id, narrative_text, backstory_text, label)

    def get_story_ids(self) -> List[str]:
        if not os.path.exists(self.data_dir):
            return []
        
        story_ids = []
        for entry in os.listdir(self.data_dir):
            if entry.startswith("story_") and os.path.isdir(os.path.join(self.data_dir, entry)):
                story_ids.append(entry.replace("story_", ""))
        return sorted(story_ids, key=lambda x: int(x) if x.isdigit() else x)
