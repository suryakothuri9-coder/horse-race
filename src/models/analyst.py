import re

class RaceAnalyst:
    """
    Advanced prediction engine for Horse and Greyhound racing.
    Analyzes historical data to generate win probabilities and insights.
    """

    def analyze_race(self, runners, race_context):
        """
        Analyzes ALL runners in a race to generate normalized probabilities.
        """
        scored_runners = []
        total_score = 0
        
        for runner in runners:
            # 1. Base Form Score (0-100)
            raw_score = self._calculate_form_score(runner.get('form', ''))
            
            # 2. Context Bonus (Fitness, Course, Distance)
            context_bonus = self._analyze_context(runner, race_context)
            
            final_score = max(raw_score + context_bonus, 1) # Min score 1
            
            scored_runners.append({
                'runner': runner,
                'score': final_score,
                'context_score': context_bonus
            })
            total_score += final_score
            
        # 3. Normalize to Probabilities and Rank
        scored_runners.sort(key=lambda x: x['score'], reverse=True)
        
        results = []
        for rank, item in enumerate(scored_runners, 1):
            probability = item['score'] / total_score if total_score > 0 else 0
            
            # Generate insight based on specific factors
            insight = self._generate_insight(item['runner'], probability, item['context_score'])
            
            results.append({
                'id': item['runner'].get('id') or item['runner'].get('name'), # fallback ID
                'win_probability': round(probability, 4),
                'predicted_rank': rank,
                'insight_text': insight
            })
            
        return results

    def _calculate_form_score(self, form_string):
        """
        Parses a form string like "1-2-1-0-3" or "1124"
        """
        if not form_string:
            return 10.0 

        runs = re.findall(r'\d', form_string)
        if not runs:
            return 10.0

        recent_runs = runs[-5:] 
        
        score = 0
        weights = [1.0, 1.2, 1.5, 2.0, 3.0] 
        current_weights = weights[-len(recent_runs):]

        for run, weight in zip(recent_runs, current_weights):
            position = int(run)
            if position == 0: position = 10 
            
            if position == 1: points = 10
            elif position == 2: points = 7
            elif position == 3: points = 5
            elif position == 4: points = 3
            else: points = 1
            
            score += points * weight

        return score


    
    def _analyze_context(self, runner, race_context):
        score = 0
        
        # --- Official Rating (Quality) ---
        # OR is the best indicator of raw ability.
        # Range approx 40 (poor) to 140+ (elite).
        # We give 0.2 points per OR point. e.g. OR 100 = +20 pts.
        if runner.get('official_rating'):
            try:
                or_val = int(runner['official_rating'])
                score += or_val * 0.2
            except: pass

        # --- Fitness ---
        if 'days_since_last_run' in runner:
            days = runner['days_since_last_run']
            if days and days > 100: score -= 10 # Rusty
            elif days and days < 7: score -= 5 # Too soon?
            elif days: score += 5 # Prime fitness
            
        # --- Course/Distance (Mocked or Real) ---
        if runner.get('course_winner'):
            score += 15
        if runner.get('distance_winner'):
            score += 10
            
        # --- Greyhounds ---
        if 'trap' in runner:
            try:
                trap = int(runner['trap'])
                if trap == 1: score += 15
            except: pass
        
        # --- Horses ---
        jockey = runner.get('jockey', '')
        if jockey and 'Moore' in jockey: 
            score += 20
        # Check for top trainers?
        trainer = runner.get('trainer', '')
        if trainer and ('Mullins' in trainer or 'Nicholls' in trainer or 'Henderson' in trainer):
             score += 10
        
        return score

    def _generate_insight(self, runner, prob, context_score):
        insights = []
        
        if prob > 0.25:
            insights.append("Strong favorite.")
        
        if runner.get('course_winner'):
            insights.append("Loves this track.")
            
        if 'days_since_last_run' in runner:
            days = runner['days_since_last_run']
            if days and days > 100: insights.append("Returning from break.")

        if runner.get('official_rating'):
            if int(runner['official_rating']) > 110:
                insights.append("High class runner.")
            
        if not insights:
            if context_score > 10: insights.append("Solid conditions.")
            else: insights.append("Outsider.")
            
        return " ".join(insights)
