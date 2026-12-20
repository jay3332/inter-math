"""Math-specific OpenType features, merged into Inter's own GSUB."""
import copy

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib.tables import otTables as ot


def fea_text(B):
    out = ["languagesystem DFLT dflt;", "languagesystem latn dflt;"]
    for tag, mapping in B.feat.items():
        if not mapping:
            continue
        out.append("feature %s {" % tag)
        if tag in B.feat_names:
            out.append('  featureNames { name "%s"; };' % B.feat_names[tag])
        for g, alt in mapping.items():
            if isinstance(alt, (list, tuple)):
                out.append("  sub %s from [%s];" % (g, " ".join(alt)))
            else:
                out.append("  sub %s by %s;" % (g, alt))
        out.append("} %s;" % tag)
    return "\n".join(out)


def apply(B, tt):
    if not any(B.feat.values()):
        return
    old = tt["GSUB"]
    old.table  # force decompilation before detaching
    del tt["GSUB"]
    addOpenTypeFeaturesFromString(tt, fea_text(B), tables=["GSUB", "name"])
    new = tt["GSUB"].table
    tt["GSUB"] = old
    t = old.table

    off = len(t.LookupList.Lookup)
    t.LookupList.Lookup.extend(new.LookupList.Lookup)
    t.LookupList.LookupCount = len(t.LookupList.Lookup)
    seen = {}
    for fr in new.FeatureList.FeatureRecord:  # one record per tag is enough
        if fr.FeatureTag in seen:
            continue
        fr.Feature.LookupListIndex = [i + off for i in fr.Feature.LookupListIndex]
        fr.Feature.LookupCount = len(fr.Feature.LookupListIndex)
        seen[fr.FeatureTag] = fr
    records = list(t.FeatureList.FeatureRecord)
    n_old = len(records)
    records.extend(seen.values())
    new_idx = list(range(n_old, len(records)))

    # 'math' (and Greek) scripts get the same feature set as the default script
    scripts = {sr.ScriptTag: sr for sr in t.ScriptList.ScriptRecord}
    for tag in ("math", "grek"):
        if tag not in scripts:
            sr = copy.deepcopy(scripts["DFLT"])
            sr.ScriptTag = tag
            t.ScriptList.ScriptRecord.append(sr)
    t.ScriptList.ScriptRecord.sort(key=lambda s: s.ScriptTag)
    t.ScriptList.ScriptCount = len(t.ScriptList.ScriptRecord)

    def langs(sr):
        if sr.Script.DefaultLangSys is not None:
            yield sr.Script.DefaultLangSys
        for lr in sr.Script.LangSysRecord:
            yield lr.LangSys

    for sr in t.ScriptList.ScriptRecord:
        for ls in langs(sr):
            ls.FeatureIndex = list(ls.FeatureIndex) + new_idx

    # keep the feature list sorted by tag and remap indices
    order = sorted(range(len(records)), key=lambda i: (records[i].FeatureTag, i))
    remap = {old_i: new_i for new_i, old_i in enumerate(order)}
    t.FeatureList.FeatureRecord = [records[i] for i in order]
    t.FeatureList.FeatureCount = len(records)
    for sr in t.ScriptList.ScriptRecord:
        for ls in langs(sr):
            ls.FeatureIndex = sorted(remap[i] for i in ls.FeatureIndex)
            ls.FeatureCount = len(ls.FeatureIndex)
            if ls.ReqFeatureIndex != 0xFFFF:
                ls.ReqFeatureIndex = remap[ls.ReqFeatureIndex]
    fv = getattr(t, "FeatureVariations", None)
    assert fv is None
