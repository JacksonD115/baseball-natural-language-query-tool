from data_loader import DataLoader
from query_router import QueryRouter

class AskQuery:

    people = DataLoader.load_people()
    df_hitting = DataLoader.load_hitting()
    df_pitching = DataLoader.load_pitching()

    while True:
        query = input("What stat would you like to know? ").strip()

        if query.lower() in ["quit", "q", "exit"]:
            print("Goodbye!")
            break
        
        if not query:
            continue

        result = QueryRouter.answer_baseball_query(query, df_pitching, df_hitting, people)
        print(result)


#/opt/anaconda3/bin/python ask_query.py