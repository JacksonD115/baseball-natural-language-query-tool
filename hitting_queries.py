import re
from filters import apply_filters

class HittingQueries:

    def query_hitting_stats(df, people, query):
        query = query.lower().strip()

        column_map = {
            'player': 'playerID',
            'year': 'yearID',
            'team': 'teamID',
            'league': 'lgID',
            'stint': 'stint',

            'game': 'G', 'games': 'G',
            'at bat': 'AB', 'at bats': 'AB', 'ab': 'AB', 'abs': 'AB',
            'run': 'R', 'runs': 'R', 'runs scored': 'R',
            'hit': 'H', 'hits': 'H',
            'double': '2B', 'doubles': '2B', '2b': '2B',
            'triple': '3B', 'triples': '3B', '3b': '3B',
            'home run': 'HR', 'home runs': 'HR', 'hr': 'HR', 'homers': 'HR', 'homer': 'HR',
            'rbi': 'RBI', 'runs batted in': 'RBI', 'rbis': 'RBI',
            'stolen base': 'SB', 'stolen bases': 'SB', 'sb': 'SB', 'steal': 'SB', 'steals': 'SB',
            'caught stealing': 'CS', 'cs': 'CS',
            'walk': 'BB', 'walks': 'BB', 'bb': 'BB', 'base on balls': 'BB',
            'strikeout': 'SO', 'strikeouts': 'SO', 'so': 'SO', 'k': 'SO', 'ks': 'SO', 'struck out': 'SO',
            'intentional walk': 'IBB', 'intentional walks': 'IBB', 'ibb': 'IBB',
            'hit by pitch': 'HBP', 'hbp': 'HBP', 'hit by pitches': 'HBP',
            'sacrifice hit': 'SH', 'sacrifice hits': 'SH', 'sh': 'SH',
            'sacrifice fly': 'SF', 'sacrifice flies': 'SF', 'sf': 'SF',
            'ground into double play': 'GIDP', 'gidp': 'GIDP',

            'batting average': 'BA', 'average': 'BA', 'ba': 'BA', 'avg': 'BA',
            'on base percentage': 'OBP', 'obp': 'OBP', 'on base': 'OBP',
            'slugging': 'SLG', 'slugging percentage': 'SLG', 'slg': 'SLG',
            'ops': 'OPS', 'on base plus slugging': 'OPS'
        }

        stat_column = None
        for term, col in sorted(column_map.items(), key=lambda x: len(x[0]), reverse=True):
            if term in query:
                stat_column = col
                break

        if not stat_column:
            return "Sorry, I couldn't identify what stat you are looking for."

        n = 10
        ascending = False
        show_all = False

        if any(phrase in query for phrase in ['all results', 'everyone', 'all players', 'all pitchers', 'all', 'show all']):
            show_all = True

        if any(word in query for word in ['least', 'fewest', 'lowest', 'worst']):
            ascending = True

        number_match = re.search(r'\b(top|bottom|first|last)\s+(\d+)\b', query)
        if number_match:
            n = int(number_match.group(2))
            if number_match.group(1) in ['bottom', 'last']:
                ascending = True

        pre_group_filters = []
        post_group_filters = []

        is_combined = any(word in query for word in ['combined', 'total', 'career', 'cumulative', 'sum'])
        group_by_player = False

        single_season = any(
            phrase in query
            for phrase in ['single season', 'individual season', 'one season']
        )

        since_match = re.search(r'\bsince\s+((?:19|20)\d{2})\b', query)

        if since_match:
            year = int(since_match.group(1))
            pre_group_filters.append(('yearID', '>=', year))
            group_by_player = not single_season
            ascending = False
        else:

            year_range_match = re.search(
            r'\b((?:19|20)\d{2})\s*(?:to|-|through)\s*((?:19|20)\d{2})\b',
            query
            )

            if year_range_match:
                year_start = int(year_range_match.group(1))
                year_end = int(year_range_match.group(2))

                pre_group_filters.append(('yearID', '>=', year_start))
                pre_group_filters.append(('yearID', '<=', year_end))

                group_by_player = not single_season

            else:
                year_match = re.search(r'\b((?:19|20)\d{2})\b', query)
                if year_match:
                    year = int(year_match.group(1))
                    pre_group_filters.append(('yearID', '==', year))

        pa_match = re.search(
            r'(?:minimum|min|at least|over|more than)\s+(\d+)\s*(?:pa|pas|plate appearances)',
            query
        )
        if pa_match:
            post_group_filters.append(('PA', '>=', int(pa_match.group(1))))

        ab_match = re.search(
            r'(?:minimum|min|at least|over|more than)\s+(\d+)\s*(?:ab|abs|at bats|at-bats)',
            query
        )
        if ab_match:
            post_group_filters.append(('AB', '>=', int(ab_match.group(1))))

        if 'qualified' in query:
            post_group_filters.append(('PA', '>=', 501))

        general_stat_filter = re.search(r'(?:minimum|min|at least|over|more than)\s+(\d+)\s+([\w\s]+)', query)

        if general_stat_filter:
            value = int(general_stat_filter.group(1))
            stat_phrase = general_stat_filter.group(2).strip()
            ascending = False

            for term, col in sorted(column_map.items(), key=lambda x: len(x[0]), reverse=True):
                if term in stat_phrase:
                    post_group_filters.append((col, '>=', value))
                    break

        try:
            result_df = df.copy()
            result_df = result_df.reset_index(drop=True)
            result_df.index = result_df.index + 1
            result_df = apply_filters(result_df, pre_group_filters)

            result_df['PA'] = result_df['AB'] + result_df['BB'] + result_df['HBP'] + result_df['SF']
            result_df['BA'] = (result_df['H'] / result_df['AB']).round(3)
            result_df['OBP'] = (
                (result_df['H'] + result_df['BB'] + result_df['HBP']) /
                (result_df['AB'] + result_df['BB'] + result_df['HBP'] + result_df['SF'])
            ).round(3)

            singles = result_df['H'] - result_df['2B'] - result_df['3B'] - result_df['HR']
            total_bases = singles + (2 * result_df['2B']) + (3 * result_df['3B']) + (4 * result_df['HR'])
            result_df['SLG'] = (total_bases / result_df['AB']).round(3)
            result_df['OPS'] = (result_df['OBP'] + result_df['SLG']).round(3)

            if group_by_player:
                sum_cols = [
                    'G', 'AB', 'R', 'H', '2B', '3B', 'HR', 'RBI', 'SB', 'CS',
                    'BB', 'SO', 'IBB', 'HBP', 'SH', 'SF', 'GIDP', 'PA'
                ]

                sum_cols = [col for col in sum_cols if col in result_df.columns]
                result_df = result_df.groupby('playerID')[sum_cols].sum().reset_index()

                result_df['BA'] = (result_df['H'] / result_df['AB']).round(3)

                result_df['OBP'] = (
                    (result_df['H'] + result_df['BB'] + result_df['HBP']) /
                    (result_df['AB'] + result_df['BB'] + result_df['HBP'] + result_df['SF'])
                ).round(3)

                singles = result_df['H'] - result_df['2B'] - result_df['3B'] - result_df['HR']
                total_bases = singles + (2 * result_df['2B']) + (3 * result_df['3B']) + (4 * result_df['HR'])
                result_df['SLG'] = (total_bases / result_df['AB']).round(3)

                result_df['OPS'] = (result_df['OBP'] + result_df['SLG']).round(3)

            result_df = apply_filters(result_df, post_group_filters)

            if stat_column not in result_df.columns:
                return f"Error: Column '{stat_column}' not found in the data."

            result_df = result_df.sort_values(stat_column, ascending=ascending)
            if not show_all:
                result_df = result_df.head(n)

            display_cols = ['playerID']

            if not group_by_player:
                display_cols.append('yearID')

            display_cols.append(stat_column)

            for col in ['AB', 'PA', 'BA', 'OBP', 'SLG', 'OPS', 'HR', 'RBI', 'H']:
                if col in result_df.columns and col not in display_cols:
                    display_cols.append(col)

            result_df = result_df[display_cols]

            result_df = result_df.merge(people, on='playerID', how='left')
            cols = ['Player Name'] + [
                c for c in result_df.columns
                if c not in ['Player Name', 'playerID']]
            result_df = result_df[cols]

            print(f"\nQuery: {query}")

            if show_all:
                print(f"Showing all {len(result_df)} matching results for {stat_column}")
            else:
                print(f"Showing top {len(result_df)} results for {stat_column}")

            if pre_group_filters:
                print("Pre-group filters:", pre_group_filters)
            if post_group_filters:
                print("Post-group filters:", post_group_filters)

            print()

            return result_df.reset_index(drop=True)

        except Exception as e:
            return f"Error processing query: {str(e)}\nTry rephrasing your question."
