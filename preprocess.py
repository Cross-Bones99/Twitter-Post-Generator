import json
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.exceptions import OutputParserException
from llm_helper import llm


def process_posts(raw_file_path, processed_file_path="data/processed_posts.json"):
    with open(raw_file_path, encoding="utf-8") as f:
        raw_posts = json.load(f)

    enriched_posts = []

    for post in raw_posts:
        metadata = extract_metadata(post["text"])
        post_with_metadata = post | metadata
        enriched_posts.append(post_with_metadata)

    unified_tags = get_unified_tags(enriched_posts)

    for post in enriched_posts:
        current_tags = post["tags"]
        post["tags"] = list(
            {unified_tags.get(tag, tag) for tag in current_tags}
        )

    with open(processed_file_path, "w", encoding="utf-8") as outfile:
        json.dump(enriched_posts, outfile, indent=4, ensure_ascii=False)


def extract_metadata(post_text):
    template = '''
    You are given a Twitter/X post. Extract metadata.

    Rules:
    1. Return a valid JSON only. No preamble.
    2. JSON must contain exactly three keys:
    - line_count (integer)
    - language (English / Hindi / Hinglish)
    - tags (array of strings, max 2)
    3. Tags should be concise and meaningful.

    Post:
    {post}
    '''

    pt = PromptTemplate.from_template(template)
    chain = pt | llm
    response = chain.invoke({"post": post_text})

    try:
        parser = JsonOutputParser()
        return parser.parse(response.content)
    except OutputParserException:
        raise OutputParserException("Failed to parse metadata JSON")


def get_unified_tags(posts_with_metadata):
    unique_tags = set()
    for post in posts_with_metadata:
        unique_tags.update(post["tags"])

    template = '''
    I will give you a list of tags related to Indian governance, development, culture, sports, technology, and national initiatives.

    Rules:
    1. Merge similar tags into a unified tag.
    2. Unified tags must follow Title Case.
    3. Output ONLY a single JSON object.
    4. Map original tag → unified tag.

    Examples:
    "Infrastructure", "Highways" → "Infrastructure Development"
    "Startup India", "Entrepreneurship" → "Startups"
    "ISRO", "Space Mission" → "Space Technology"

    Tags:
    {tags}
    '''

    pt = PromptTemplate.from_template(template)
    chain = pt | llm
    response = chain.invoke({"tags": json.dumps(list(unique_tags))})

    try:
        parser = JsonOutputParser()
        return parser.parse(response.content)
    except OutputParserException:
        raise OutputParserException("Failed to parse unified tags JSON")


if __name__ == "__main__":
    process_posts("data/RawPosts.json", "data/processed_posts.json")
