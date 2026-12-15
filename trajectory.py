# Our query:
# (noft("apollo 11")) OR(noft("moon landing")) OR ((noft("moon landing")) AND(noft("hoax"))) OR ((noft("apollo 11")) AND(noft("hoax"))) OR ((noft("moon landing")) AND(noft("fake")))
# Sources: Newspapers; Wire Feeds; Blogs, Podcasts, and Websites; Magazines
# Language: English
# Limit to: Full Text
# import os

# Build directory structure for data storage
# root_path = "proquest_data"
# for i in range(0, 60, 5):
#     start_date = i + 1969
#     end_date = start_date + 4
#     os.mkdir(os.path.join(root_path, f"{start_date}-{end_date}"))


import os
import re
TOKEN_RE = re.compile(r"[a-z]+(?:'[a-z]+)?")
def tokenize(text):
    return TOKEN_RE.findall(text.lower())
def get_full_text_from_sources(dir):
    file = open(dir, "r")
    full_texts = []
    full_text = []
    add = False
    label = ''
    old_label = ''
    for line in file:
        if "full text" in line.lower():
            label = line[9:10]
            if full_text != []: # so the previous text is complete
                if old_label.isnumeric(): # only add sources that have been labeled
                    full_texts.append([full_text, old_label])
                full_text = []
            add = True
        if add:
            full_text.append(line)
        if line == "\n" and full_text != []:
            old_label = label
            add = False
    # If this is the last source in text file
    if not add and old_label.isnumeric():
        full_texts.append([full_text, old_label])
    num_tokens = 0
    for text in full_texts:
        tokens = [tokenize(t) for c in text for t in c]
        num_tokens += len(tokens)
        # for subtoken in tokens:
        #     # print(len(subtoken))
        #     num_tokens += len(subtoken)
    # print("NUM TOKENS: ", num_tokens)
    print(num_tokens)

    return full_texts

def get_texts_by_time_bucket():
    time_buckets = []
    for i in range(0, 40, 5):
        start = 1989 + i
        dir = f"proquest_data/{start}-{start+4}/10_docs.txt"
        time_buckets.append(get_full_text_from_sources(dir))
    return time_buckets

year_bucket_map = {0:"1989-1993", 1:"1994-1998", 2:"1999-2003", 3:"2004-2008", 4:"2009-2013", 5:"2014-2018", 6:"2019-2023", 7:"2024-2028"}
bucket_year_map = {"1969-1973": 0, "1974-1978": 1, "1979-1983":2, "1984-1988":3, "1989-1993":4, "1994-1998":5, "1999-2003":6, "2004-2008":7, "2009-2013":8, "2014-2018":9, "2019-2023":10, "2024-2028":11}
def compare_buckets(year1, year2):
    import collections, collections.abc
    collections.Mapping = collections.abc.Mapping     # shifterator 0.3 predates Python 3.10
    import shifterator as sh
    from collections import Counter

    import nltk
    nltk.download("stopwords", quiet=True)
    from nltk.corpus import stopwords
    STOP = set(stopwords.words("english"))
    import re
    TOKEN_RE = re.compile(r"[a-z]+(?:'[a-z]+)?")
    def tokenize(text):
        return TOKEN_RE.findall(text.lower())

    texts = get_texts_by_time_bucket()

    bucket1_tokens = [tokenize(t) for c in texts[year1] for t in c]
    bucket2_tokens = [tokenize(t) for c in texts[year2] for t in c]

    from sklearn.feature_extraction.text import CountVectorizer
    all_tokens = []
    # num_tokens = 0
    for text in texts:
        tokens = [tokenize(t) for c in text for t in c]
        for subtoken in tokens:
            # print(len(subtoken))
            # num_tokens += len(subtoken)
            all_tokens.extend(subtoken)
    print(all_tokens)
    vectorizer = CountVectorizer()
    X = vectorizer.fit_transform(all_tokens)
    vocab = vectorizer.get_feature_names_out()
    print("Vocab: ", vocab)
    print(len(vocab), " words")
    # print("NUM TOKENS: ", num_tokens)

    all_y1, all_y2 = [t for c in bucket1_tokens for t in c], [t for c in bucket2_tokens for t in c]
    f_md = {w: n for w, n in Counter(all_y1).items() if w not in STOP}
    f_pp = {w: n for w, n in Counter(all_y2).items() if w not in STOP}
    shift = sh.JSDivergenceShift(type2freq_1=f_md, type2freq_2=f_pp, base=2, alpha=1)
    shift.get_shift_graph(top_n=25, title=f"JS divergence shift: Bucket {year_bucket_map[year1]} vs Bucket {year_bucket_map[year2]}",
                        system_names=[f"Range {year_bucket_map[year2]}", f"Range {year_bucket_map[year2]}"],
                        cumulative_inset=False, text_size_inset=False)
# compare_buckets(0, 6)


def get_text_from_image(path, name):
    from PIL import Image
    import pytesseract
    import pymupdf
    pdf_path = os.path.join(path, name + ".pdf")
    # Convert pdf to png
    doc = pymupdf.open(pdf_path)
    for i, page in enumerate(doc):
        pix = page.get_pixmap(dpi=300)
        pix.save(f"{path}/{name}-{i}.png")

        # Apply OCR and write text to file
        image = Image.open(f"{path}/{name}-{i}.png")
        text = pytesseract.image_to_string(image)
        print(text)
        outfile = open(f"{path}/ocr_texts.txt", "a")
        outfile.write("*"*100 + "\n")
        outfile.write(name + "\n")
        text = text.replace("\n\n", "\n")
        outfile.write("Full Text:" + text + "\n\n")
        outfile.close()
# names of OCR samples
# names = ["A_Moon_Landing_What_Moon_Land", "After_Apollo_11_emspan_cla", "Astronauts_Confident_of_Moon_L", "Flawless_Return_of_Apollo_10_S", "SPLASHDOWN_DAY_EMSPAN_CLAS"]
# names = ["A_Giant_Leap_Was_Importance_o", "Apollo_11_Astronauts_Mark_5th_", "Astronauts_mark_landing_on_moo", "Moon_landing_plus_five_years", "Moon_Landing_Put_World_in_Pers"]
# names = ["10_Years_ago,_a_Giant_Step_for", "For_Friday's_CHILD_emspan_", "Moon_Landing_Climaxed_Space_Fl", "ProQuestDocuments-2026-11-27", "THE_STAMP_CLUB_NIEU_HONORS_E"]
# names = ["1984_A_Good_Year_in_Space", "Apollo_11_milepost_looking_ba", "Reagan_to_ease_industry_path_f", "The_first_men_on_the_Moon"]
buckets = ["1969-1973", "1974-1978", "1979-1983", "1984-1988", "1989-1993", "1994-1998", "1999-2003", "2004-2008", "2009-2013", "2014-2018", "2019-2023", "2024-2028"]
files = ["ocr_texts.txt","ocr_texts.txt","ocr_texts.txt","ocr_texts.txt", "10_docs.txt","10_docs.txt","10_docs.txt","10_docs.txt","10_docs.txt","10_docs.txt","10_docs.txt","10_docs.txt",]

# Update json containing all text
# for b,f in zip(buckets, files):
#     import json
#     dir = f"proquest_data/{b}/{f}"
#     texts = get_full_text_from_sources(dir)
#     for j, text_info in enumerate(texts):
#         text = text_info[0]
#         label = text_info[1]
#         data_file = open("data.json", "r")
#         data = json.load(data_file)
#         data_file.close()
#         key = f"{b}-({j})"
#         data[key] = [b, label, text]
#         data_file = open("data.json", "w")
#         json.dump(data, data_file, ensure_ascii=False, indent=4)
#         data_file.close()

import json
bucket_year_map = {"1969-1973": 0, "1974-1978": 1, "1979-1983":2, "1984-1988":3, "1989-1993":4, "1994-1998":5, "1999-2003":6, "2004-2008":7, "2009-2013":8, "2014-2018":9, "2019-2023":10, "2024-2028":11}
data_file = open("full_data.json", "r")
data = json.load(data_file)
data_file.close()
from sklearn.feature_extraction.text import CountVectorizer
vectorizer = CountVectorizer()
all_tokens = []
conspiracy_tokens = [[] for _ in range(12)]
factual_tokens = [[] for _ in range(12)]
anti_tokens = [[] for _ in range(12)]
factual_articles = []
conspiracy_articles = []
all_tokens_by_article = []
docs = []
import string
from nltk.stem import PorterStemmer
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
nltk.download('punkt_tab')
nltk.download('stopwords')
for article in data.keys():
    bucket = data[article][0]
    label = data[article][1]
    text = data[article][2]
    # Each line is separated by \n, split into individual words!
    words = []
    for line in text:
        words.extend(tokenize(line.strip('\n')))
        
    # text = words
    text_no_space = ''
    for line in text:
        text_no_space += line.strip('\n')
    text = text_no_space
    # print(text)

    # PREPROCESSING
    # 1 lowercasing
    # text = [word.lower() for word in text]
    words = [w.lower() for w in words]
    text = text.lower()
    # 2 remove punctuation
    # text = [word.translate(str.maketrans('', '', string.punctuation)) for word in text]
    text = text.translate(str.maketrans('', '', string.punctuation))
    words = [w.translate(str.maketrans('', '', string.punctuation)) for w in words]
    # 3 stemming
    stemmer = PorterStemmer()
    words = [stemmer.stem(w) for w in words]
    # 4 stopwords
    text = text.split()
    text = [word for word in text if word not in stopwords.words('english')]
    string_text = ''
    for t in text:
        string_text += ' ' + t
    
  
    bucket_index = bucket_year_map[bucket]
    if label == "3":
        # all_tokens.extend(words)

        # all_tokens_by_article.append(words)

        # running_text = ''
        if len(factual_tokens[bucket_index]) > 0:
            factual_tokens[bucket_index].extend(text)
            # running_text = 
        else:
            factual_tokens[bucket_index] = text
        # for token in 
        # factual_tokens[bucket_index].extend(text)
        factual_articles.append(text)
    elif label =="1" or label=="2":
        all_tokens_by_article.append(words)
        all_tokens.extend(words)
        if len(anti_tokens[bucket_index]) > 0:
            anti_tokens[bucket_index].extend(text)
            # running_text = 
        else:
            anti_tokens[bucket_index] = text
        # conspiracy_tokens[bucket_index].extend(text)
        conspiracy_articles.append(text)
    else:
        all_tokens_by_article.append(words)
        all_tokens.extend(words)

        if len(conspiracy_tokens[bucket_index]) > 0:
            conspiracy_tokens[bucket_index].extend(text)
            # running_text = 
        else:
            conspiracy_tokens[bucket_index] = text
        # conspiracy_tokens[bucket_index].extend(text)
        conspiracy_articles.append(text)
    docs.append({"book":label, "chapter":bucket_index, "title":"a", "text":string_text})

    # tokens = [tokenize(word) for word in text]
    # print(tokens)
    # all_tokens.extend(words)
    # all_tokens_by_article.append(words)
X = vectorizer.fit_transform(all_tokens)
# print(X)
vocab = vectorizer.get_feature_names_out()
print("Vocab: ", vocab)
print(len(vocab), " words")

# print(factual_tokens)
from collections import Counter
import numpy as np
import matplotlib.pyplot as plt

######################################################
# Entropy by article or section (not really meaningful results)
######################################################
# def entropy(tokens):
#     p = np.array(list(Counter(tokens).values()), dtype=float); p /= p.sum()
#     return -(p * np.log2(p)).sum()

# fig, ax = plt.subplots(figsize=(7, 4))
# ax.hist([entropy(t) for t in factual_articles if t != []], bins=20, alpha=0.6, label="Factual Articles")
# ax.hist([entropy(t) for t in conspiracy_articles if t != []], bins=20, alpha=0.6, label="Conspiratorial Chapters")
# # ax.hist([entropy(t) for t in anti_tokens if t != []], bins=20, alpha=0.6, label="Anti-Conspiratorial Chapters")
# ax.set(xlabel="entropy (bits)", ylabel="year buckets", title="Vocabulary spread, per chapter"); ax.legend()
# plt.tight_layout(); plt.show()

######################################################
# Shape of vocab frequencies
######################################################
counts = Counter(all_tokens)
freqs = np.array(sorted(counts.values(), reverse=True))

fig, axes = plt.subplots(1, 2, figsize=(11, 4))
axes[0].hist(freqs, bins=60, color="steelblue")
axes[0].set(title="Word frequencies, linear axis", xlabel="times a word appears", ylabel="number of words")
axes[1].hist(freqs, bins=np.logspace(0, np.log10(freqs.max()), 40), color="steelblue")
axes[1].set(xscale="log", yscale="log", title="Same data, log-log axes", xlabel="times a word appears")
plt.tight_layout(); plt.show()
fig.savefig("figures/time_a_word_appears.png", dpi=300)
threshold = 10



# Helper to avoid overlapping labels
def too_many_neighbors(coords, list_coords):
    for c in list_coords:
        if abs(coords[0] - c[0]) < 2* threshold and abs(coords[1] - c[1]) < threshold:
            print("true")
            return True
    return False

import pandas as pd
docfreq = Counter()
for toks in all_tokens_by_article:
    docfreq.update(set(toks))
stats = pd.DataFrame({"cf": pd.Series(counts), "df": pd.Series(docfreq)}).dropna()
stats["burstiness"] = stats.cf / stats.df

annotations = []
fig, ax = plt.subplots(figsize=(7, 5))
ax.scatter(stats.df, stats.cf, s=4, alpha=0.3, color="steelblue")
ax.set(xscale="log", yscale="log", xlabel="document frequency (articles containing the word)",
       ylabel="collection frequency (total count)", title="Where a word lives")
for w in ["claim", "moon", "land", "conspiraci", "space", "hoax", "nasa", "fake", "theori", "video", "prove", "studio", "creat"]:
    if w in stats.index:
        annotation_y = 2 + np.random.randint(-30, 30) + stats.cf[w]
        annotation_x = 4 + stats.df[w]
        annotation_coords = (annotation_x, annotation_y)
        while too_many_neighbors(annotation_coords, annotations):
            annotation_y = 2 + np.random.randint(-30, 30) + stats.cf[w]
            annotation_x = 4 + stats.df[w]
            annotation_coords = (annotation_x, annotation_y)
        annotations.append(annotation_coords)
        ax.annotate(w, (stats.df[w], stats.cf[w]), fontsize=9, color="darkred",
                    textcoords="offset points", xytext=(annotation_x - stats.df[w], annotation_y - stats.cf[w]), arrowprops=dict(arrowstyle="-", color="gray", lw=1))


print("Most bursty words (count / documents), stopwords removed, count >= 30:")
content = stats[(stats.cf >= 40) & ~stats.index.isin(stopwords.words('english'))]
print(content.sort_values("burstiness", ascending=False).head(12).round(1))
print("LEAST")
print(content.sort_values("burstiness", ascending=False).tail(12).round(1))
plt.tight_layout(); plt.show()
fig.savefig("figures/where_a_word_lives_conspiracy.png", dpi=300)





df = pd.DataFrame(docs)
df["tokens"] = df.text.map(tokenize)

# print(df)
import operator
def word_trajectory(wa, book):
    word_sum = np.zeros(12)
    for word in wa:
        for b in book:
            sub = df[(df.book == b)]
            for idx, row in sub.iterrows():
                new_count = row["tokens"].count(word) / max(len(row["tokens"]), 1) * 100
                word_sum[row["chapter"]] += new_count
    return np.arange(0,12), word_sum

theme_words = {"anti conspiracy": ["prove", "evidence", "ridiculous", "debunk", "truth"],
               "pro conspiracy": ["fake", "hoax", "video", "footage", "secret", "studio", "believe", "wind"],
               "neutral conspiracy": ["accomplishment", "crew", "success", "feat", "innovation", "science", "step", "astronaut", "land"],
                }
label_map = {"anti conspiracy": "Against Conspiracy",
             "pro conspiracy": "Supporting Conspiracy",
             "neutral conspiracy": "Neutral/Focus on the Accomplishment",
             }
fig, axes = plt.subplots(1, 1, figsize=(11, 3.5))
for ax, (book, words) in zip([axes], [("Presence of Conspiratorial Terms in Apollo 11 Articles", ["anti conspiracy", "pro conspiracy", "neutral conspiracy",])]):
    bs = ["1", "2", "3", "4", "5"] # look at all articles! just because the main theme isn't conspiracy doesn't mean it isnt mentioned
    x_total = pd.DataFrame()
    y_total = []
    bottom = np.zeros(12)
    for w in words:
        keywords = theme_words[w]
        x, y = word_trajectory(keywords, bs)
        ax.plot(x, y, label=label_map[w])
    ax.set(title=book, xlabel="", ylabel="per 100 tokens")
    ax.set_xticks(np.arange(12), labels=buckets, rotation=45)
    ax.legend()
plt.tight_layout(); plt.show()
fig.savefig("figures/trajectory_of_conspiracy_themed_terms.png", dpi=300)
