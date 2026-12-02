- select which news comment should be collected from YT
    - collect around 7500 comments
    - it should be a combination of language - i choose amharic, affan-oromo and english
    - having a news with similar catagory of topic is preferable for each language

- organize the comments with relevant features like
    - Column	Purpose
    - comment_id	Unique comment identifier
    - comment_text	Original comment
    - published_at	Publication date
    - platform	YouTube
    - source	Media company/channel
    - video_id	Associated video
    - video_title	Context of the comment
    - topic	News subcategory
    - language	Detected language
    - like_count	Optional engagement information
    - collected_at	Collection timestamp

- having EDA on the dataset like
    - media source
    - word distribution
- text processing
    - language identification
    - tokenization
    - normalization 
    - stop word removal
    