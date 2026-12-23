"""Add native frame-caption toggles to a prepared, animation-free PPTX slide."""

from itertools import count

from lxml import etree


def add_frame_toggles(slide_xml, pairs):
    """Add a two-click sequence for each (hit_shape_id, cover_shape_id) pair."""
    p = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
    if slide_xml.tag != p + "sld" or slide_xml.find(p + "timing") is not None:
        raise ValueError("Expected a slide with no existing timing tree")

    pairs = [(str(hit), str(cover)) for hit, cover in pairs]
    shape_ids = [shape.get("id") for shape in slide_xml.iter(p + "cNvPr")]
    used = {shape_id for pair in pairs for shape_id in pair}
    if not pairs or len(used) != 2 * len(pairs):
        raise ValueError("Each hit area and cover must have its own shape ID")
    if any(shape_ids.count(shape_id) != 1 for shape_id in used):
        raise ValueError("All referenced shape IDs must exist exactly once on the slide")
    time_ids = count(1)

    def node(parent, tag, **attributes):
        return etree.SubElement(parent, p + tag, **attributes)

    def time_node(parent, **attributes):
        return node(parent, "cTn", id=str(next(time_ids)), **attributes)

    def condition(parent, kind="stCondLst", event=None, hit=None, delay="0"):
        cond = node(node(parent, kind), "cond", delay=delay)
        if event:
            cond.set("evt", event)
            target = node(cond, "tgtEl")
            if hit is None:
                node(target, "sldTgt")
            else:
                node(target, "spTgt", spid=hit)

    def group(parent, delay="0", **attributes):
        time = time_node(node(parent, "par"), fill="hold", **attributes)
        condition(time, delay=delay)
        return node(time, "childTnLst")

    timing = etree.Element(p + "timing")
    root = time_node(
        node(node(timing, "tnLst"), "par"),
        dur="indefinite", restart="never", nodeType="tmRoot",
    )
    children = node(root, "childTnLst")
    main = node(children, "seq", concurrent="1", nextAc="seek")
    time_node(main, dur="indefinite", nodeType="mainSeq")
    condition(main, "prevCondLst", "onPrev")
    condition(main, "nextCondLst", "onNext")

    for hit, cover in pairs:
        seq = node(children, "seq", concurrent="1", nextAc="seek")
        time = time_node(
            seq, restart="whenNotActive", fill="hold",
            evtFilter="cancelBubble", nodeType="interactiveSeq",
        )
        condition(time, event="onClick", hit=hit)
        node(node(time, "endSync", evt="end", delay="0"), "rtn", val="all")
        steps = node(time, "childTnLst")
        for delay, preset_class, visibility in (
            ("0", "exit", "hidden"), ("indefinite", "entr", "visible")
        ):
            effects = group(group(steps, delay))
            action = group(
                effects, presetID="1", presetClass=preset_class,
                presetSubtype="0", nodeType="clickEffect",
            )
            setting = node(action, "set")
            behavior = node(setting, "cBhvr")
            condition(time_node(behavior, dur="1", fill="hold"))
            node(node(behavior, "tgtEl"), "spTgt", spid=cover)
            node(node(behavior, "attrNameLst"), "attrName").text = "style.visibility"
            node(node(setting, "to"), "strVal", val=visibility)
        condition(seq, "nextCondLst", "onClick", hit)

    extension_list = slide_xml.find(p + "extLst")
    position = len(slide_xml) if extension_list is None else slide_xml.index(extension_list)
    slide_xml.insert(position, timing)
