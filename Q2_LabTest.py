import streamlit as st
import json

# --------------------------------------------------
# JSON RULE SET (FROM PROVIDED FILE)
# --------------------------------------------------

rules_json = """
[
  {
    "name": "Windows open → turn AC off",
    "priority": 100,
    "conditions": [["windows_open", "==", true]],
    "action": {
      "ac_mode": "OFF",
      "fan_speed": "LOW",
      "setpoint": null,
      "reason": "Windows are open"
    }
  },
  {
    "name": "No one home → eco mode",
    "priority": 90,
    "conditions": [["occupancy", "==", "EMPTY"], ["temperature", ">=", 24]],
    "action": {
      "ac_mode": "ECO",
      "fan_speed": "LOW",
      "setpoint": 27,
      "reason": "Home empty; save energy"
    }
  },
  {
    "name": "Hot & humid (occupied) → cool strong",
    "priority": 80,
    "conditions": [["occupancy", "==", "OCCUPIED"], ["temperature", ">=", 30], ["humidity", ">=", 70]],
    "action": {
      "ac_mode": "COOL",
      "fan_speed": "HIGH",
      "setpoint": 23,
      "reason": "Hot and humid"
    }
  },
  {
    "name": "Hot (occupied) → cool",
    "priority": 70,
    "conditions": [["occupancy", "==", "OCCUPIED"], ["temperature", ">=", 28]],
    "action": {
      "ac_mode": "COOL",
      "fan_speed": "MEDIUM",
      "setpoint": 24,
      "reason": "Temperature high"
    }
  },
  {
    "name": "Slightly warm (occupied) → gentle cool",
    "priority": 60,
    "conditions": [["occupancy", "==", "OCCUPIED"], ["temperature", ">=", 26], ["temperature", "<", 28]],
    "action": {
      "ac_mode": "COOL",
      "fan_speed": "LOW",
      "setpoint": 25,
      "reason": "Slightly warm"
    }
  },
  {
    "name": "Night (occupied) → sleep mode",
    "priority": 75,
    "conditions": [["occupancy", "==", "OCCUPIED"], ["time_of_day", "==", "NIGHT"], ["temperature", ">=", 26]],
    "action": {
      "ac_mode": "SLEEP",
      "fan_speed": "LOW",
      "setpoint": 26,
      "reason": "Night comfort"
    }
  },
  {
    "name": "Too cold → turn off",
    "priority": 85,
    "conditions": [["temperature", "<=", 22]],
    "action": {
      "ac_mode": "OFF",
      "fan_speed": "LOW",
      "setpoint": null,
      "reason": "Already cold"
    }
  }
]
"""

rules = json.loads(rules_json)

# --------------------------------------------------
# CONDITION EVALUATOR
# --------------------------------------------------

def evaluate_condition(facts, condition):
    key, operator, value = condition
    if operator == "==":
        return facts[key] == value
    elif operator == ">=":
        return facts[key] >= value
    elif operator == "<=":
        return facts[key] <= value
    elif operator == "<":
        return facts[key] < value
    elif operator == ">":
        return facts[key] > value
    return False

def rule_matches(rule, facts):
    return all(evaluate_condition(facts, cond) for cond in rule["conditions"])

# --------------------------------------------------
# STREAMLIT UI
# --------------------------------------------------

st.set_page_config(page_title="Rule-Based AC Controller (JSON)", layout="centered")
st.title("Rule-Based Smart Home AC Controller (JSON Rules)")

st.header("Home Conditions")

temperature = st.number_input("Temperature (°C)", value=22)
humidity = st.number_input("Humidity (%)", value=46)
occupancy = st.selectbox("Occupancy", ["OCCUPIED", "EMPTY"])
time_of_day = st.selectbox("Time of Day", ["MORNING", "AFTERNOON", "EVENING", "NIGHT"])
windows_open = st.checkbox("Windows Open", value=False)

facts = {
    "temperature": temperature,
    "humidity": humidity,
    "occupancy": occupancy,
    "time_of_day": time_of_day,
    "windows_open": windows_open
}

if st.button("Evaluate AC Decision"):
    matched = [rule for rule in rules if rule_matches(rule, facts)]

    if matched:
        selected = max(matched, key=lambda r: r["priority"])
        action = selected["action"]

        st.subheader("Selected Rule")
        st.write(f"**{selected['name']}**")
        st.write(f"**Priority:** {selected['priority']}")

        st.subheader("AC Settings")
        st.write(f"**Mode:** {action['ac_mode']}")
        st.write(f"**Fan Speed:** {action['fan_speed']}")
        st.write(f"**Setpoint:** {action['setpoint'] if action['setpoint'] else '-'}")
        st.write(f"**Reason:** {action['reason']}")

    else:
        st.warning("No matching rule found. AC remains unchanged.")
