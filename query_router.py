from hitting_queries import HittingQueries
from pitching_queries import PitchingQueries

class QueryRouter:

    def answer_baseball_query(query, df_pitching, df_hitting, people):
        query_lower = query.lower()

        pitching_keywords = [
            'pitcher', 'pitching', 'era', 'innings', 'whip',
            'saves', 'save', 'relief', 'reliever', 'starter', 'allowed'
        ]

        hitting_keywords = [
            'hitter', 'hitting', 'batting', 'batter',
            'home run', 'homer', 'rbi', 'double', 'triple',
            'batting average', 'slugging', 'ops', 'obp',
            'runs', 'hits', 'stolen base', 'sb'
        ]

        is_pitching = any(word in query_lower for word in pitching_keywords)
        is_hitting = any(word in query_lower for word in hitting_keywords)

        if is_hitting and not is_pitching:
            return HittingQueries.query_hitting_stats(df_hitting, people, query)

        if is_pitching and not is_hitting:
            return PitchingQueries.query_pitching_stats(df_pitching, people, query)

        if any(word in query_lower for word in ['hr', 'home', 'rbi', 'ops', 'obp', 'batting', 'slugging']):
            return HittingQueries.query_hitting_stats(df_hitting, people, query)
        
        return PitchingQueries.query_pitching_stats(df_pitching, people, query)
