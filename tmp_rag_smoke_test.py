from chat.services.rag_service import rag_service

def run_case(query, filters=None, top_k=3):
    print("=" * 60)
    print("Q:", query)
    items = rag_service.retrieve(query, filters=filters, top_k=top_k)
    print("Hit:", len(items))
    for i, x in enumerate(items, 1):
        print(f"{i}. {x['term']} HSK{x['hsk_level']} score={x['score']}")
    print(rag_service.build_context(items))
    print()

run_case("请解释一下 虽然...但是... 的用法")
run_case("因为和所以有什么区别")
run_case("解释一下内卷")