import pandas as pd

class DataLoader:

    @staticmethod
    def load_people(path="data/People.csv"):
        people = pd.read_csv(path)
        people["Player Name"] = people["nameFirst"].fillna("") + " " + people["nameLast"].fillna("")
        people["Player Name"] = people["Player Name"].str.strip()
        return people[["playerID", "Player Name"]]

    @staticmethod
    def load_hitting(path="data/Batting.csv"):
        df_hitting = pd.read_csv(path)

        df_hitting["PA"] = (
            df_hitting["AB"].fillna(0)
            + df_hitting["BB"].fillna(0)
            + df_hitting["HBP"].fillna(0)
            + df_hitting["SF"].fillna(0)
        )

        df_hitting["BA"] = (df_hitting["H"] / df_hitting["AB"]).round(3)

        df_hitting["OBP"] = (
            (df_hitting["H"] + df_hitting["BB"] + df_hitting["HBP"]) /
            (df_hitting["AB"] + df_hitting["BB"] + df_hitting["HBP"] + df_hitting["SF"])
        ).round(3)

        singles = df_hitting["H"] - df_hitting["2B"] - df_hitting["3B"] - df_hitting["HR"]
        total_bases = singles + (2 * df_hitting["2B"]) + (3 * df_hitting["3B"]) + (4 * df_hitting["HR"])

        df_hitting["SLG"] = (total_bases / df_hitting["AB"]).round(3)
        df_hitting["OPS"] = (df_hitting["OBP"] + df_hitting["SLG"]).round(3)

        return df_hitting

    @staticmethod
    def load_pitching(path="data/Pitching.csv"):
        df_pitching = pd.read_csv(path)
        return df_pitching
