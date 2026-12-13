"""V3 structural fixes; previous confirmation is now regression, never fresh validation."""
import importlib.util
import re

from automation_v2 import OUT, structural_number


def article_label(text):
    # Reuse the project's existing structural grammar, including Pasa] 416.
    from build_explanations import heading
    parsed=heading(text,'UU-1-2023',None)
    if parsed and parsed[0]=='article' and str(parsed[1]).isdigit():
        return int(parsed[1])
    return None


def install_v3(module):
    previous=module.body_band

    def body_band(pos):
        try:
            return previous(pos)
        except ValueError:
            pass
        lines=module.grouped_lines(pos['words']);banner=False;marker=None
        for line in lines:
            text=' '.join(w['t'] for w in line)
            if re.search(r'PRESIDEN|REPUBLIK\s+INDONESIA',text,re.I):
                banner=True
            if article_label(text) is not None or re.match(r'^(?:BAB|BUKU|Bagian|Paragraf)\b',text):
                break
            compact=re.sub(r'\s+','',text)
            hit=re.fullmatch(r'([0-9OIlLT]{1,4})-',compact)
            center=(min(w['x'] for w in line)+max(w['x']+w['w'] for w in line))/2
            if banner and hit and structural_number(hit[1]) is not None and abs(center-pos['width']/2)<pos['width']*.15:
                marker=line
                break
        if marker is None:
            raise ValueError('Printed page marker missing; dynamic body boundary unresolved')
        top=max(w['y']+w['h'] for w in marker)+1;bottom=pos['height']
        evidence=[{'kind':'one_sided_header_marker_with_banner','text':' '.join(w['t'] for w in marker),'bbox_y':top}]
        for line in lines:
            text=' '.join(w['t'] for w in line)
            if re.match(r'^SK\s*No',text,re.I):
                bottom=min(w['y'] for w in line)-1
                evidence.append({'kind':'footer_marker','text':text,'bbox_y':bottom})
                break
        for line in reversed(lines):
            text=' '.join(w['t'] for w in line);y=min(w['y'] for w in line)
            if y<bottom and re.search(r'(?:\.\s*){3,}$',text):
                bottom=y-1;evidence.append({'kind':'continuation_cue','text':text,'bbox_y':bottom});break
            if top<y<bottom:
                break
        return top,bottom,evidence

    module.root_number=article_label
    module.body_band=body_band
    return module


def regression_engine():
    spec=importlib.util.spec_from_file_location('automation_frozen_v2',OUT/'frozen/compare_candidate_v2.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return install_v3(module)
