
def calculate_form_score(result):

    exercise = result.get("exercise")
    measurements = result.get("measurements", {})

    scores = []

    def range_score(value, minimum, maximum, tolerance):
        if value is None:
            return None

        if minimum <= value <= maximum:
            return 100

        if value < minimum:
            difference = minimum - value
        else:
            difference = value - maximum

        return max(0, round(100 * (1 - difference / tolerance)))

    if exercise in ["plank", "push_up"]:

        alignment = measurements.get(
            "body_alignment_degrees"
        )

        score = range_score(
            alignment, 165, 195, 30
        )

        if score is not None:
            scores.append(score)

    if exercise == "wall_sit":

        knee_angle = measurements.get(
            "knee_angle_degrees"
        )

        score = range_score(
            knee_angle, 80, 100, 40
        )

        if score is not None:
            scores.append(score)

    if exercise == "bicep_curl":

        torso_variation = measurements.get(
            "torso_variation_degrees"
        )

        if torso_variation is not None:
            score = max(
                0,
                round(100 - torso_variation * 10)
            )
            scores.append(score)

    if not scores:
        return {
            "score": None,
            "status": "WAITING FOR MEASUREMENTS"
        }

    final_score = round(sum(scores) / len(scores))

    if final_score >= 85:
        status = "GOOD"
    elif final_score >= 60:
        status = "NEEDS IMPROVEMENT"
    else:
        status = "POOR"

    return {
        "score": final_score,
        "status": status
    }
