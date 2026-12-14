from knowledge import search_faq

question = input("Ask BookMate AI a travel question: ")

answer = search_faq(question)

print("\nBookMate AI:", answer)