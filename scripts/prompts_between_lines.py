"""Guyanonymous' Prompts Between Lines.

Adds a "between lines" choice to the built-in "Prompts from File or Textbox"
script's "Insert prompts at the" option. With it, each line from the list goes
between the lines of the main prompt box:

    every line above the last one   (the start of every prompt)
    <the line from the list>
    the last line                   (the end of every prompt)

The same is done for the negative prompt when a list line has --negative_prompt.

The built-in script is not changed on disk. This extension adds the choice to its
radio button and wraps its run() while a "between lines" job runs, so it works
with the stock script and with copies that have more choices (such as a
placeholder mode). Without the extension the script works as before.
"""

import functools
import inspect

from modules import script_callbacks, scripts

BETWEEN = "between lines"
TARGET_TITLE = "Prompts from File or Textbox"
RADIO_SUFFIX = "prompts_from_file_or_textbox_prompt_position"
LOG = "[Prompts Between Lines]"


def split_base(base):
    """Split a prompt box into (head, tail): tail is the last non-empty line.

    Returns None when there are fewer than two non-empty lines.
    """
    lines = (base or "").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    filled = [i for i, line in enumerate(lines) if line.strip()]
    if len(filled) < 2:
        return None
    last = filled[-1]
    head = "\n".join(lines[:last]).rstrip()
    tail = lines[last].strip()
    return head, tail


def insert_between(base, line):
    """Put line between the head and the last line of base.

    Falls back to adding the line at the end when base has fewer than two lines.
    """
    line = (line or "").strip()
    if not line:
        return base
    parts = split_base(base)
    if parts is None:
        return f"{base} {line}" if base else line
    head, tail = parts
    return f"{head}\n{line}\n{tail}"


def rebuild(final, base):
    """The built-in script made final as f"{base} {line}"; rebuild it with the line between.

    Leaves final alone when it wasn't built that way (no line, or an empty base).
    """
    if not base or not isinstance(final, str):
        return final
    prefix = base + " "
    if not final.startswith(prefix):
        return final
    return insert_between(base, final[len(prefix):])


def wrap_run(cls):
    original = cls.run
    if getattr(original, "_between_lines_wrapped", False):
        return

    try:
        params = list(inspect.signature(original).parameters)
        position_index = params.index("prompt_position") - 2  # after self and p
    except (ValueError, TypeError):
        print(f"{LOG} the script's run() has no prompt_position argument; not added")
        return

    run_globals = getattr(original, "__globals__", None)
    if not run_globals or "process_images" not in run_globals:
        print(f"{LOG} the script doesn't call process_images as expected; not added")
        return

    @functools.wraps(original)
    def run(self, p, *args, **kwargs):
        args = list(args)
        if "prompt_position" in kwargs:
            position = kwargs["prompt_position"]
        elif len(args) > position_index:
            position = args[position_index]
        else:
            position = None

        if position != BETWEEN:
            return original(self, p, *args, **kwargs)

        # Let the built-in script add each line at the end, then move the line
        # between the start and end lines just before the image is made.
        if "prompt_position" in kwargs:
            kwargs["prompt_position"] = "end"
        else:
            args[position_index] = "end"

        base_prompt = p.prompt or ""
        base_negative = p.negative_prompt or ""
        if split_base(base_prompt) is None:
            print(f"{LOG} the prompt box has fewer than two lines; adding each list line at the end")

        real_process_images = run_globals["process_images"]

        def process_images(copy_p, *a, **kw):
            copy_p.prompt = rebuild(copy_p.prompt, base_prompt)
            copy_p.negative_prompt = rebuild(copy_p.negative_prompt, base_negative)
            return real_process_images(copy_p, *a, **kw)

        run_globals["process_images"] = process_images
        try:
            return original(self, p, *args, **kwargs)
        finally:
            run_globals["process_images"] = real_process_images

    run._between_lines_wrapped = True
    cls.run = run
    print(f"{LOG} added \"{BETWEEN}\" to {TARGET_TITLE}")


def patch_script_class():
    # Every copy is wrapped: some installs load more than one (for example a
    # backup copy left in the scripts folder).
    found = 0
    for data in scripts.scripts_data:
        cls = data.script_class
        try:
            title = cls.title(cls)
        except Exception:
            title = None
        if title == TARGET_TITLE or cls.__name__ == "PromptsFromTexts":
            wrap_run(cls)
            found += 1
    if not found:
        print(f"{LOG} couldn't find the {TARGET_TITLE} script; nothing added")
    return found > 0


def add_radio_choice(component, **kwargs):
    elem_id = kwargs.get("elem_id") or getattr(component, "elem_id", None) or ""
    if not elem_id.endswith(RADIO_SUFFIX):
        return
    choices = getattr(component, "choices", None)
    if choices is None:
        return
    values = [c[1] if isinstance(c, (tuple, list)) else c for c in choices]
    if BETWEEN in values:
        return
    sample = choices[0] if choices else None
    entry = (BETWEEN, BETWEEN) if isinstance(sample, (tuple, list)) else BETWEEN
    component.choices = list(choices) + [entry]


script_callbacks.on_before_ui(patch_script_class)
script_callbacks.on_after_component(add_radio_choice)
