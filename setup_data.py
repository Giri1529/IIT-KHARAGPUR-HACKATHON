import os
import pandas as pd
import shutil
import json

def setup_data():
    base_dir = os.getcwd()
    train_csv_path = os.path.join(base_dir, "train.csv")
    test_csv_path = os.path.join(base_dir, "test.csv")
    dataset_dir = os.path.join(base_dir, "dataset")

    # Mapping book names to filenames
    # Based on directory listing: "In search of the castaways.txt", "The Count of Monte Cristo.txt"
    book_map = {
        "In Search of the Castaways": "In search of the castaways.txt",
        "The Count of Monte Cristo": "The Count of Monte Cristo.txt"
    }

    # Ensure output directories exist
    os.makedirs(os.path.join(dataset_dir, "train"), exist_ok=True)
    os.makedirs(os.path.join(dataset_dir, "test"), exist_ok=True)

    def process_split(csv_path, split_name):
        if not os.path.exists(csv_path):
            print(f"Warning: {csv_path} not found.")
            return

        df = pd.read_csv(csv_path)
        print(f"Processing {split_name}: {len(df)} items")

        for _, row in df.iterrows():
            story_id = str(row['id'])
            book_name = row['book_name']
            backstory = row['content']
            
            # Directory for this story
            story_dir = os.path.join(dataset_dir, split_name, f"story_{story_id}")
            os.makedirs(story_dir, exist_ok=True)

            # Write backstory
            with open(os.path.join(story_dir, "backstory.txt"), "w", encoding="utf-8") as f:
                f.write(str(backstory))

            # Copy narrative
            if book_name in book_map:
                src_book_path = os.path.join(base_dir, book_map[book_name])
                if os.path.exists(src_book_path):
                    shutil.copy(src_book_path, os.path.join(story_dir, "narrative.txt"))
                else:
                    print(f"Error: Book file '{src_book_path}' not found for story {story_id}")
            else:
                print(f"Error: Unknown book '{book_name}' for story {story_id}")

            # Write label if training
            if split_name == "train" and 'label' in row:
                label_val = 1 if row['label'] == 'consistent' else 0
                with open(os.path.join(story_dir, "label.json"), "w", encoding="utf-8") as f:
                    json.dump({"label": label_val}, f)

    process_split(train_csv_path, "train")
    process_split(test_csv_path, "test")
    print("Data setup complete.")

if __name__ == "__main__":
    setup_data()
