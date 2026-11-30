from tools import TOOLS, TOOL_FUNCS

MODEL = "claude-sonnet-5-5"
SYSTEM = ("Kamu agen yang menyelesaikan tugas dengan tool. Gunakan tool bila perlu, "
          "jangan menebak angka atau fakta. Jawab dalam bahasa Indonesia.")


def run_agent(client, question: str, max_steps: int = 8, verbose: bool = True) -> str:
    messages = [{"role": "user", "content": question}]
    for step in range(max_steps):
        resp = client.messages.create(model=MODEL, max_tokens=1024, system=SYSTEM,
                                      tools=TOOLS, messages=messages)
        messages.append({"role": "assistant", "content": resp.content})
        if resp.stop_reason != "tool_use":
            return "".join(b.text for b in resp.content if b.type == "text")
        results = []
        for block in resp.content:
            if block.type == "tool_use":
                if verbose:
                    print(f"[step {step}] {block.name}({block.input})")
                try:
                    out, is_err = TOOL_FUNCS[block.name](**block.input), False
                except Exception as e:
                    out, is_err = f"ERROR: {e}", True
                results.append({"type": "tool_result", "tool_use_id": block.id,
                                "content": str(out), "is_error": is_err})
        messages.append({"role": "user", "content": results})
    return "Batas langkah tercapai tanpa jawaban final."


if __name__ == "__main__":
    import sys

    import anthropic
    from dotenv import load_dotenv
    load_dotenv()
    print(run_agent(anthropic.Anthropic(), " ".join(sys.argv[1:]) or "Berapa (1234*56)+789?"))
