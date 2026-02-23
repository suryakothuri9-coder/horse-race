from src.models.analyst import RaceAnalyst

def test_analyst():
    print("Testing RaceAnalyst...")
    analyst = RaceAnalyst()
    
    # TestCase 1: Good Form
    runner_good = {'form': '1-1-2-1', 'jockey': 'Moore'}
    result_good = analyst.analyze_runner(runner_good, {'course': 'Ascot'})
    print(f"Good Runner Result: {result_good}")
    assert result_good['win_probability'] > 0.3, "Win probability should be high for good form"
    
    # TestCase 2: Bad Form
    runner_bad = {'form': '0-0-6-5', 'jockey': 'Unknown'}
    result_bad = analyst.analyze_runner(runner_bad, {'course': 'Ascot'})
    print(f"Bad Runner Result: {result_bad}")
    assert result_bad['win_probability'] < 0.2, "Win probability should be low for bad form"

    print("Analyst Tests Passed!")

if __name__ == "__main__":
    test_analyst()
