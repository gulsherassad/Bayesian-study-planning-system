from pgmpy.inference import BeliefPropagation
from planner_bn import model
from decision import util, get_meu_action, actions

# simple tests for the study planner
# each test prints PASS or FAIL

passed = 0
failed = 0


def check(name, condition):
    global passed, failed
    if condition:
        print("PASS:", name)
        passed = passed + 1
    else:
        print("FAIL:", name)
        failed = failed + 1


def student(level, d1, d2, d3, days):
    return {'StudentLevel': level, 'Difficulty_C1': d1, 'Difficulty_C2': d2,
            'Difficulty_C3': d3, 'DaysLeft': days}


inference = BeliefPropagation(model)

# test 1: the model is valid (CPT columns add up to 1 and match the arrows)
check("model is valid", model.check_model())

# test 2: the network has 10 variables
check("network has 10 variables", len(model.nodes()) == 10)

# test 3: struggling student, all hard, exam soon should most likely have high study need
ev = student('struggling', 'hard', 'hard', 'hard', 'few')
need = inference.query(variables=['StudyNeed'], evidence=ev)
print("  P(StudyNeed=high) =", round(need.get_value(StudyNeed='high'), 2))
check("struggling + all hard + exam soon -> high study need is most likely",
      need.get_value(StudyNeed='high') > 0.5)

# test 4: advanced student, all easy, exam far should most likely have low study need
ev = student('advanced', 'easy', 'easy', 'easy', 'many')
need = inference.query(variables=['StudyNeed'], evidence=ev)
print("  P(StudyNeed=low) =", round(need.get_value(StudyNeed='low'), 2))
check("advanced + all easy + exam far -> low study need is most likely",
      need.get_value(StudyNeed='low') > 0.5)

# test 5: stress should be higher when the exam is close
few = inference.query(variables=['Stress'], evidence={'DaysLeft': 'few'})
many = inference.query(variables=['Stress'], evidence={'DaysLeft': 'many'})
print("  P(Stress=high) few days =", round(few.get_value(Stress='high'), 2), " many days =", round(many.get_value(Stress='high'), 2))
check("stress is higher when the exam is close",
      few.get_value(Stress='high') > many.get_value(Stress='high'))

# test 6: harder concept should mean lower mastery
easy = inference.query(variables=['Mastery_C2'], evidence={'StudentLevel': 'struggling', 'Difficulty_C2': 'easy'})
hard = inference.query(variables=['Mastery_C2'], evidence={'StudentLevel': 'struggling', 'Difficulty_C2': 'hard'})
check("hard concept -> lower mastery than easy concept",
      hard.get_value(Mastery_C2='high') < easy.get_value(Mastery_C2='high'))

# test 7: every utility value is between -10 and +10
ok = True
for need_level in ['low', 'medium', 'high']:
    for stress in ['low', 'high']:
        for action in actions:
            u = util(need_level, stress, action)
            if u < -10 or u > 10:
                ok = False
check("all utility values are between -10 and +10", ok)

# test 8: each scenario picks the expected action
expected = [
    (student('struggling', 'hard', 'hard', 'hard', 'few'), 'intense'),
    (student('struggling', 'hard', 'hard', 'hard', 'many'), 'practice'),
    (student('struggling', 'easy', 'easy', 'easy', 'few'), 'practice'),
    (student('struggling', 'easy', 'easy', 'easy', 'many'), 'light'),
    (student('advanced', 'hard', 'hard', 'hard', 'few'), 'light'),
    (student('advanced', 'easy', 'hard', 'easy', 'few'), 'light'),
    (student('advanced', 'easy', 'easy', 'easy', 'few'), 'rest'),
    (student('advanced', 'easy', 'easy', 'easy', 'many'), 'rest'),
]
picked = []
for ev, want in expected:
    best, eu = get_meu_action(ev)
    picked.append(best)
    name = ev['StudentLevel'] + ", " + ev['Difficulty_C1'] + "/" + ev['Difficulty_C2'] + "/" + \
        ev['Difficulty_C3'] + ", " + ev['DaysLeft'] + " days left -> " + want
    check(name, best == want)

# test 9: all 4 actions get picked at least once
check("all 4 actions get picked at least once", len(set(picked)) == 4)

print()
print(passed, "passed,", failed, "failed")