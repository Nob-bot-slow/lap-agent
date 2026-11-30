import chromadb
from chromadb.api.models.Collection import Collection
from chromadb.utils import embedding_functions

from backend.app.common.exceptions import BusinessException
from backend.app.config import BASE_DIR, settings

KB_DIR = BASE_DIR / "data" / "kb"
# 向量库已迁移到 docker 里的 chroma 服务（宿主机 8001 -> 容器内 8000）
# data/chroma 是早期 PersistentClient 留下的本地数据，现在不再读取，可自行删除
COLLECTION_NAME = "lab_kb"
_collection = None
_embedding_fn = embedding_functions.OpenAIEmbeddingFunction(
    api_key=settings.EMBEDDING_API_KEY,
    api_base=settings.EMBEDDING_BASE_URL,
    model_name=settings.EMBEDDING_MODEL,
)


def get_collcetion() -> Collection:
    """向量库的初始化（连 docker 中的 chroma 服务）"""
    global _collection
    if _collection is not None:
        return _collection
    KB_DIR.mkdir(parents=True, exist_ok=True)

    try:
        client = chromadb.HttpClient(host=settings.CHROMA_HOST, port=settings.CHROMA_PORT)
        # 主动探活，避免连不上时把异常一路抛到前端变成看不懂的 500
        client.heartbeat()
    except Exception as e:
        raise BusinessException(
            message=f"向量库连接失败（{settings.CHROMA_HOST}:{settings.CHROMA_PORT}），"
                    f"请确认 chroma 容器已启动，且端口未被 FastAPI 的 8000 占用",
            code=503,
        ) from e

    col = client.get_or_create_collection(
        name=COLLECTION_NAME, embedding_function=_embedding_fn
    )
    if col.count() == 0:
        ids = []
        docs = []
        metas = []
        for path in sorted(KB_DIR.glob("*.md")):
            text = path.read_text(encoding="UTF-8").strip()
            if not text:
                continue
            docs.append(text)
            ids.append(path.stem)
            metas.append({"source": path.name})
        if docs:
            col.add(ids=ids, documents=docs, metadatas=metas)
    _collection = col
    return col


def search(query: str):
    """根据关键字去检索向量库"""
    col = get_collcetion()
    if col.count() == 0:
        return ""
    limit = min(5, col.count())
    res = col.query(query_texts=[query], n_results=limit)
    docs = (res.get("documents") or [[]])[0]
    metas = (res.get("metadatas") or [[]])[0]
    distances = (res.get("distances") or [[]])[0]
    """
    以下是检索出来的资料：
    [预约规则.md]
    # 实验室预约规则...

    [安全规范.md]
    安全规范....
    """
    score_parts = []
    for doc, metas, dist in zip(docs, metas, distances):
        # 0-1 越接近1表示越相关
        score = 1 / (1 + dist)
        if score < 0.5:
            continue
        name = metas.get("source") or ""
        score_parts.append({"score": score, "content": f"[{name}]\n{doc}"})
    print(f"检索出来的 score_parts：{score_parts}")
    score_parts.sort(key=lambda x: x["score"], reverse=True)
    final_parts = [item["content"] for item in score_parts[:2]]
    return "\n\n".join(final_parts)