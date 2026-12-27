from src.stack import Stack
import pendulum


class Session:
    def __init__(self):
        pass

    def stack_to_string(self, user_stack):
        return "-".join(user_stack)

    def process_answers(self, answers):
        print('answers ->', answers)
        res = dict()
        res["shift"] = answers[0]
        res["counter_stage_1"] = answers[1]
        res["counter_stage_2"] = answers[2]
        res["shift_date"] = answers[3]
        return res

    def process_stages(self, user_stages):
        print('YES')
        stages = Stack()
        user_stages.split('-')
        print(user_stages)
        for stage in user_stages.split('-'):
            stages.push(stage)
        print('stages->', stages.storage)
        return stages
