def memory_manager(state):

    query = state["query"]

    current_topic = state.get("current_topic", "")

    if current_topic and current_topic.lower() in query.lower():

        print("保留上下文")

        state["retain_context"] = True

    else:

        print("清空上下文")

        state["retain_context"] = False

        state["context"] = ""

    return state