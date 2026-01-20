from llm_helper import llm
from fewshot import FewShotPosts

few_shot = FewShotPosts()

def get_length_str(length):
    if length == "Short":
        return "less than 5 lines"
    elif length == "Medium":
        return " 5 lines to 10 lines"
    else:
        return "more than 10 lines"



def get_prompt(length, language, tag):
    length_str = get_length_str(length)

    prompt = f'''
    Generate a Twitter or X post using the below information.

    1) Topic: {tag}
    2) Length: {length_str}
    3) Language: {language}
    If Language is Hinglish then it means it is a mix of Hindi and English. 
    The script for the generated post should always be English.
    '''
    # prompt = prompt.format(post_topic=tag, post_length=length_str, post_language=language)

    examples = few_shot.get_filtered_posts(length, language, tag)

    if len(examples) > 0:
        prompt += "4) Use the writing style as per the following examples."

    for i, post in enumerate(examples):
        post_text = post['text']
        prompt += f'\n\n Example {i+1}: \n\n {post_text}'

        if i == 1: # Use max two samples
            break

    return prompt


def generate_post(tag, language, length):
    prompt= get_prompt(length, language, tag)
    response=llm.invoke(prompt)
    return response.content



if __name__=="__main__":
    print(generate_post("Short", "English", "Artificial Intelligence"))