"""Bounded, explainable text similarity against supplied reference sources."""
import re
import math
import unicodedata
from nltk.tokenize import RegexpTokenizer
from rapidfuzz import fuzz
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

TOKENIZER = RegexpTokenizer(r"\w+", flags=re.UNICODE)
MAX_TEXT = 12000
MAX_SOURCES = 20

def normalize(text):
    if not isinstance(text, str) or len(text) > MAX_TEXT:
        raise ValueError('Each document must be text of at most 12,000 characters.')
    return ' '.join(TOKENIZER.tokenize(unicodedata.normalize('NFKC', text).casefold()))

def validate(text):
    result = normalize(text)
    if len(result.split()) < 3:
        raise ValueError('Each document must contain at least three words.')
    return result

def passages(text):
    # Split into sentences, then bounded overlapping windows of up to 35 words.
    for sentence in re.split(r'[.!?\n]+', text):
        words = normalize(sentence).split()
        if len(words) < 5:
            continue
        for start in range(0, len(words), 25):
            segment = words[start:start+35]
            if len(segment) >= 5:
                yield ' '.join(segment)
            if start+35 >= len(words):
                break

def compare(query, sources, threshold=65):
    """Return ranked results; scores are heuristic, not plagiarism probabilities."""
    if not isinstance(threshold, (int,float)) or not math.isfinite(threshold) or not 0 < threshold <= 100:
        raise ValueError('Threshold must be greater than 0 and at most 100.')
    q = validate(query)
    if not isinstance(sources, dict) or not 1 <= len(sources) <= MAX_SOURCES:
        raise ValueError('Provide between 1 and 20 reference documents.')
    names = list(sources)
    if any(not isinstance(n,str) or not n.strip() or len(n)>200 for n in names):
        raise ValueError('Source names must contain 1–200 characters.')
    docs = [q] + [validate(sources[n]) for n in names]
    word = TfidfVectorizer(ngram_range=(1,2), token_pattern=r'(?u)\b\w+\b').fit_transform(docs)
    char = TfidfVectorizer(analyzer='char', ngram_range=(3,5)).fit_transform(docs)
    ws = cosine_similarity(word[0:1],word[1:]).ravel()
    cs = cosine_similarity(char[0:1],char[1:]).ravel()
    qp = list(passages(query))
    rows = []
    for i,name in enumerate(names):
        s = docs[i+1]
        fuzzy = fuzz.ratio(q,s)
        overall = 100*(.55*ws[i]+.25*cs[i])+.20*fuzzy
        # Exact five-word windows detect copied passages embedded in longer documents.
        qwords, swords = q.split(),s.split()
        shingles = {tuple(swords[j:j+5]) for j in range(len(swords)-4)}
        qgrams = {tuple(qwords[j:j+5]) for j in range(len(qwords)-4)}
        containment = 100*len(qgrams & shingles)/max(1,len(qgrams))
        sp = list(passages(sources[name]))
        matches=[]
        for p in qp:
            if sp:
                best=max(sp,key=lambda x:fuzz.ratio(p,x))
                similarity=fuzz.ratio(p,best)
                if similarity>=threshold:
                    matches.append({'input_passage':p,'source_passage':best,'similarity':round(similarity,2)})
        matches.sort(key=lambda x:x['similarity'],reverse=True)
        score=max(overall,containment)
        if q==s: score=100.0
        rows.append(dict(source=name,score=round(min(100,score),2),word_cosine=round(100*ws[i],2),char_cosine=round(100*cs[i],2),fuzzy=round(fuzzy,2),query_5gram_overlap=round(containment,2),flag=bool(score>=threshold or matches),passages=matches[:5]))
    return sorted(rows,key=lambda x:(x['flag'],x['score']),reverse=True)
