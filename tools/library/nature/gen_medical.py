"""Diseases (Disease Ontology, CC0) and anatomy (Uberon, CC BY 3.0) by group, merged with the WordNet sets."""
import re, math, pickle
from common import *
from obo import load, children, desc
from patterns import patterns, answerable
from gen_wordnet import members, entries

def merge(*lists):
    idx = {}; out = []
    for L in lists:
        for d, al, s in L:
            names = [d] + list(al)
            hit = next((idx[norm(n)] for n in names[:1] if norm(n) in idx), None)
            if hit is None:
                hit = next((idx[norm(n)] for n in al if norm(n) in idx), None)
            if hit is None:
                out.append([d, list(al), s]); hit = len(out) - 1
            else:
                out[hit][1] += names; out[hit][2] = max(out[hit][2], s)
            for n in names: idx.setdefault(norm(n), hit)
    return [tuple(x) for x in out]

T = load(SRC + '/doid.obo', 'DOID:'); C = children(T); byname = {v['name']: k for k, v in T.items()}
OKAC = set('SARS AIDS HIV ALS ADHD COPD MRSA PTSD OCD MERS'.split())
def acr(s):
    return any(re.match(r'^[A-Z][A-Z0-9+-]{1,}$', w) and w not in OKAC for w in re.split(r'[ ]', s))
BADN = re.compile(r'\d|autosomal|X-linked|Y-linked|susceptib|\btype [IVX]+|obsolete|\bNOS\b|mitochondrial DNA|/|,|\(|\bwith\b|\bdue to\b|syndromic|\bdisease of\b|organ system|cell type|benign neoplasm$|monogenic|\bquadrant\b|\bperiampullary\b|overlapping', re.I)
ROMAN = re.compile(r'\b[IVX]{2,}[A-Z]?$')
def dents(root):
    out = []
    for k in desc(C, byname[root]):
        t = T[k]; n = t['name']
        if BADN.search(n) or ROMAN.search(n) or len(n.split()) > 5 or bad(n): continue
        syn = [s for s, ty in t['syn'] if ty == 'EXACT' and len(s) < 60 and not re.search(r'\(disorder\)|\(finding\)|,|\bNOS\b|\[|\(', s)]
        best = n; bp = pop(n) - (3 if acr(n) else 0)
        for s in syn:
            if BADN.search(s) or bad(s) or acr(s): continue
            p = pop(s)
            if p > bp + 0.9 and len(s) > 3: best, bp = s, p
        out.append((cap(best), [cap(x) for x in [n] + syn if x != best], bp - 0.15 * max(0, len(best.split()) - 2)))
    return out

DO = [ # DOID group, wording, q, optional WordNet spec
 ('disease', 'a disease or disorder', 5, 'disease.1 disorder.1'),
 ('cancer', 'a type of cancer', 5, 'cancer.1 malignancy.1 malignant_tumor.1'),
 ('nervous system disease', 'a disease or disorder of the nervous system', 4, 'nervous_disorder.1 brain_disorder.1'),
 ('brain disease', 'a brain disease or disorder', 4, 'brain_disorder.1'),
 ('neurodegenerative disease', 'a disease that slowly damages the brain or nerves', 3, ''),
 ('eye disease', 'an eye disease or vision problem', 4, 'visual_impairment.1 eye_disease.1'),
 ('skin disease', 'a skin disease or skin condition', 5, 'skin_disease.1'),
 ('bone disease', 'a disease or disorder of the bones', 3, ''),
 ('gastrointestinal system disease', 'a disease of the stomach or digestive system', 4, ''),
 ('intestinal disease', 'a disease of the intestines or bowel', 3, ''),
 ('cardiovascular system disease', 'a disease of the heart or blood vessels', 4, 'cardiovascular_disease.1 heart_disease.1'),
 ('heart disease', 'a heart disease or heart problem', 4, 'heart_disease.1'),
 ('disease of mental health', 'a mental health disorder', 4, 'mental_disorder.1'),
 ('endocrine system disease', 'a hormone or gland disorder', 3, ''),
 ('disease by infectious agent', 'an infectious disease people can catch', 5, 'communicable_disease.1 infectious_disease.1'),
 ('bacterial infectious disease', 'a disease caused by bacteria', 4, ''),
 ('viral infectious disease', 'a disease caused by a virus', 5, ''),
 ('fungal infectious disease', 'a disease caused by a fungus', 2, 'fungal_infection.1'),
 ('parasitic infectious disease', 'a disease caused by a parasite or worm', 3, 'infestation.1'),
 ('parasitic helminthiasis infectious disease', 'a disease caused by parasitic worms', 1, ''),
 ('hematopoietic system disease', 'a blood disease or disorder', 3, 'blood_disease.1'),
 ('anemia', 'a type of anaemia (anemia)', 2, 'anemia.1'),
 ('urinary system disease', 'a disease of the kidneys or bladder', 3, 'kidney_disease.1'),
 ('kidney disease', 'a kidney disease', 3, 'kidney_disease.1'),
 ('respiratory system disease', 'a disease of the lungs or airways', 4, 'respiratory_disease.1'),
 ('muscular disease', 'a muscle disease', 2, ''),
 ('genetic disease', 'a genetic disease or condition', 4, 'genetic_disease.1'),
 ('disease of metabolism', 'a metabolic disease', 2, ''),
 ('immune system disease', 'a disease or disorder of the immune system', 3, 'autoimmune_disease.1 immunological_disorder.1'),
 ('autoimmune disease', 'an autoimmune disease', 3, 'autoimmune_disease.1'),
 ('allergic disease', 'a type of allergy', 5, 'allergy.1'),
 ('mouth disease', 'a disease of the mouth, teeth or gums', 3, ''),
 ('tooth disease', 'a tooth problem or dental disease', 3, ''),
 ('auditory system disease', 'an ear or hearing disorder', 3, ''),
 ('syndrome', 'a medical syndrome', 4, 'syndrome.1'),
 ('sarcoma', 'a type of sarcoma', 1, 'sarcoma.1'),
 ('lymphoma', 'a type of lymphoma', 1, 'lymphoma.1'),
 ('leukemia', 'a type of leukaemia (leukemia)', 2, 'leukemia.1'),
 ('carcinoma', 'a type of carcinoma', 2, 'carcinoma.1'),
 ('dermatitis', 'a type of eczema, rash or dermatitis', 3, 'dermatitis.1 eczema.1'),
 ('cardiomyopathy', 'a disease of the heart muscle', 1, ''),
 ('epilepsy', 'a type of epilepsy or seizure', 2, 'epilepsy.1 seizure.1'),
 ('musculoskeletal system disease', 'a disease of the bones, joints or muscles', 4, 'bone_disease.1 arthritis.1'),
 ('connective tissue disease', 'a joint or connective tissue disease', 2, ''),
 ('thyroid gland disease', 'a thyroid disease', 2, ''),
 ('liver disease', 'a liver disease', 3, 'liver_disease.1'),
 ('hepatobiliary disease', 'a disease of the liver, gallbladder or bile ducts', 2, ''),
 ('lung disease', 'a lung disease', 4, 'lung_disease.1'),
 ('upper respiratory tract disease', 'a nose, throat or sinus illness', 4, ''),
 ('neuropathy', 'a nerve disease (neuropathy)', 2, ''),
 ('movement disease', 'a movement disorder', 3, ''),
 ('vascular disease', 'a disease of the arteries or veins', 3, ''),
 ('blood coagulation disease', 'a bleeding or clotting disorder', 2, ''),
 ('retinal disease', 'a disease of the retina', 2, ''),
 ('corneal disease', 'a disease of the cornea', 1, ''),
 ('cataract', 'a type of cataract', 1, 'cataract.1'),
 ('spinal disease', 'a disease or problem of the spine', 3, ''),
 ('nose disease', 'a disease of the nose', 2, ''),
 ('stomach disease', 'a stomach disease', 3, ''),
 ('esophageal disease', 'a disease of the oesophagus (gullet)', 1, ''),
 ('pancreas disease', 'a disease of the pancreas', 2, ''),
 ('developmental disorder of mental health', 'a developmental or learning disorder', 3, ''),
 ('cognitive disorder', 'a disorder that affects memory or thinking', 3, ''),
 ('nervous system cancer', 'a brain tumour or cancer of the nervous system', 2, ''),
 ('gastrointestinal system cancer', 'a cancer of the digestive system', 3, ''),
 ('skin cancer', 'a type of skin cancer', 3, ''),
 ('benign neoplasm', 'a benign (non-cancerous) tumour', 2, 'benign_tumor.1'),
 ('hematologic cancer', 'a type of blood cancer', 3, ''),
 ('bone cancer', 'a type of bone cancer', 2, ''),
 ('endocrine gland cancer', 'a cancer of the glands', 2, ''),
 ('leukocyte disease', 'a disorder of the white blood cells', 1, ''),
 ('nutrition disease', 'a disease caused by poor nutrition', 4, ''),
 ('acquired metabolic disease', 'a disease linked to diet or metabolism', 3, ''),
 ('inherited metabolic disorder', 'an inherited metabolic disorder', 1, ''),
 ('lysosomal storage disease', 'a lysosomal storage disease', 1, ''),
 ('muscular dystrophy', 'a type of muscular dystrophy', 1, ''),
 ('primary immunodeficiency disease', 'an immune deficiency disorder', 1, ''),
 ('hair disease', 'a hair or scalp disorder', 3, ''),
 ('peripheral nervous system disease', 'a disorder of the nerves outside the brain and spine', 2, ''),
 ('spinal cord disease', 'a disease of the spinal cord', 1, ''),
 ('large intestine cancer', 'a cancer of the bowel or colon', 2, ''),
 ('communication disorder', 'a speech, language or communication disorder', 3, 'speech_disorder.1'),
 ('physical disorder', 'a birth defect or physical disorder', 2, 'birth_defect.1'),
 ('ocular motility disease', 'a problem with eye movement', 1, 'strabismus.1'),
 ('keratosis', 'a disease that thickens the skin', 1, ''),
 ('sweat gland disease', 'a sweat gland disorder', 1, ''),
 ('nephritis', 'a type of kidney inflammation', 1, ''),
 ('cerebrovascular disease', 'a disease of the blood vessels in the brain', 2, ''),
 ('heart conduction disease', 'a heart rhythm problem', 3, ''),
 ('coronary artery disease', 'a disease of the heart arteries', 2, ''),
 ('laryngeal disease', 'a disease of the voice box (larynx)', 1, ''),
 ('bronchial disease', 'a disease of the bronchi', 1, ''),
 ('biliary tract disease', 'a disease of the gallbladder or bile ducts', 1, ''),
 ('bone development disease', 'a disease that affects how bones develop', 1, ''),
 ('cartilage disease', 'a cartilage disease', 1, ''),
 ('systemic mycosis', 'a fungal infection inside the body', 1, ''),
 ('agnosia', 'a type of agnosia (failure to recognise things)', 1, 'agnosia.1'),
 ('psychotic disorder', 'a psychotic disorder', 2, 'psychosis.1'),
 ('lymphatic system disease', 'a disease of the lymphatic system', 1, ''),
]
U = load(SRC + '/uberon.obo', 'UBERON:'); UI = children(U); UP = children(U, True); uname = {v['name']: k for k, v in U.items()}
FMA = {k for k, v in U.items() if any(x.startswith('FMA:') for x in v['xref'])}
UB = re.compile(r'\b(endochondral|element|zone|segment|subdivision|complex|structure|cluster|material|developing|embryonic|embryo|vertebrate|fin|autopod\w*|zeugopod\w*|stylopod\w*|fused|presumptive|primordium|anlage|cell part|organ part|adjacent|entity|mesenchyme|blastema|region|set of|regional|gross|primary|individual|appendage|pre-|condensation|acropodium|digitopodium|epithelium of|lumen of|wall of|lamina propria|mucosa of|submucosa|serosa|vasculature|collection|surface|unit of|component|entire|somite|fetal|fetus|prostat\w*|penis|penile|vagin\w*|vulva\w*|clitor\w*|test[ie]s|testicular|scrot\w*|anal|anus|rect\w+|perine\w*|gonad\w*|uter\w*|ovar\w*|labi\w+ maj\w*|labi\w+ min\w*|nipple|urethr\w*|sperm\w*|semin\w*|crus of)\b', re.I)
def fix(n):
    n = re.sub(r'\bmanual digit 1\b', 'thumb', n); n = re.sub(r'\bpedal digit 1\b', 'big toe', n)
    n = re.sub(r'\bmanus\b', 'hand', n); n = re.sub(r'\bpes\b', 'foot', n); n = re.sub(r'\bpedal\b', 'foot', n); n = re.sub(r'\bmanual\b', 'hand', n)
    n = re.sub(r'\bforelimb\b', 'arm', n); n = re.sub(r'\bhindlimb\b', 'leg', n)
    return n
def uents(root, part, allow=None):
    out = []
    for k in desc(UP if part else UI, uname[root]):
        if k not in FMA: continue
        t = U[k]; n = fix(t['name'])
        if UB.search(n) or re.search(r'\d|,|/|\(', n) or len(n.split()) > 5 or bad(n): continue
        if allow and not re.search(allow, n): continue
        syn = [fix(s) for s, ty in t['syn'] if ty == 'EXACT' and len(s) < 50 and not re.search(r'\d|,|\(|/', s) and not UB.search(s)]
        best = n; bp = pop(n)
        for s in syn:
            p = pop(s)
            if p > bp + 0.8 and len(s) > 3 and len(s.split()) <= 4: best, bp = s, p
        out.append((cap(best), [cap(x) for x in [n] + syn if x != best], bp - 0.15 * max(0, len(best.split()) - 2)))
    return out
UL = [ # roots, use part_of?, wording, q, WordNet spec, name filter
 ('bone element', 0, 'a bone in the human body', 5, 'bone.1', None),
 ('muscle organ', 0, 'a muscle in the human body', 4, 'muscle.1', None),
 ('artery', 0, 'an artery in the human body', 3, 'artery.1', None),
 ('vein', 0, 'a vein in the human body', 2, 'vein.1', None),
 ('nerve', 0, 'a nerve in the human body', 3, 'nerve.1', None),
 ('ligament', 0, 'a ligament or tendon', 2, 'ligament.1 tendon.1', None),
 ('skeletal joint', 0, 'a joint between bones', 3, 'joint.1', None),
 ('gland', 0, 'a gland in the human body', 3, 'gland.1', None),
 ('regional part of brain', 0, 'a region of the brain', 3, '~brain.1', None),
 ('brain', 1, 'any part of the brain', 3, '~brain.1 ~cerebrum.1 ~hindbrain.1', None),
 ('heart', 1, 'a part of the heart', 3, '~heart.2', None),
 ('eye', 1, 'a part of the eye', 4, '~eye.1', None),
 ('ear', 1, 'a part of the ear', 4, '~ear.1 ~external_ear.1 ~inner_ear.1 ~middle_ear.1', None),
 ('mouth', 1, 'a part of the mouth or throat', 4, '~mouth.1 tooth.1', None),
 ('skull', 1, 'a part of the skull', 3, '~skull.1', None),
 ('manus', 1, 'a part of the hand', 4, '~hand.1 finger.1', None),
 ('pes', 1, 'a part of the foot', 4, '~foot.1 ~human_foot.1 toe.1', None),
 ('neck', 1, 'a part of the neck or throat', 3, '~neck.1', None),
 ('face', 1, 'a part of the face', 5, '~face.1 ~human_face.1', None),
 ('digestive system', 1, 'a part of the digestive system', 4, '~digestive_system.1', None),
 ('respiratory system', 1, 'a part of the breathing system', 4, '~respiratory_system.1', None),
 ('renal system', 1, 'a part of the kidneys or urinary system', 2, '', None),
 ('immune system', 1, 'a part of the immune or lymph system', 2, '', None),
 ('skin of body', 1, 'a part or layer of the skin', 2, '~skin.1', None),
 ('vertebral column', 1, 'a part of the spine', 3, '~spinal_column.1', None),
 ('nervous system', 1, 'a part of the nervous system', 3, '~nervous_system.1 neural_structure.1', None),
 ('cardiovascular system', 1, 'a part of the heart and circulation', 3, 'blood_vessel.1 ~heart.2', None),
 ('leg', 1, 'a part of the leg', 5, '~leg.1', None),
 ('forelimb bone', 0, 'a bone in the arm or hand', 4, '', None),
 ('hindlimb bone', 0, 'a bone in the leg or foot', 4, '', None),
 ('head bone', 0, 'a bone in the head or face', 3, '', None),
 ('hindlimb muscle', 0, 'a muscle in the leg', 3, '', None),
 ('forelimb muscle', 0, 'a muscle in the arm or hand', 3, '', None),
 ('craniocervical muscle', 0, 'a muscle in the head or neck', 2, '', None),
 ('pelvic complex muscle', 0, 'a muscle in the hips, legs or feet', 3, '', None),
 ('pectoral complex muscle', 0, 'a muscle in the shoulders or arms', 3, '', None),
 ('muscle of vertebral column', 0, 'a muscle in the back', 2, '', None),
 ('sulcus', 0, 'a groove (sulcus) in the body or brain', 1, '', None),
 ('gyrus', 0, 'a fold (gyrus) of the brain', 1, '', None),
 ('foramen of skull', 0, 'an opening in the skull', 1, '', None),
 ('craniofacial suture', 0, 'a suture (seam) of the skull', 1, '', None),
 ('ganglion', 0, 'a ganglion (nerve cluster)', 1, 'ganglion.1', None),
 ('cartilage element', 0, 'a cartilage in the body', 1, '', None),
 ('lymph node', 0, 'a group of lymph nodes', 1, '', None),
 ('duct', 0, 'a duct in the body', 2, 'duct.1', None),
 ('epithelium', 0, 'a type of epithelium (body lining)', 1, 'epithelium.1', None),
 ('head', 1, 'a part of the head', 5, '~head.1', None),
 ('abdomen', 1, 'something inside the belly (abdomen)', 4, '', None),
 ('thoracic segment of trunk', 1, 'something in the chest', 4, '', None),
 ('trunk blood vessel', 0, 'a blood vessel in the chest or belly', 1, '', None),
 ('head blood vessel', 0, 'a blood vessel in the head', 1, '', None),
 ('limb blood vessel', 0, 'a blood vessel in an arm or leg', 1, '', None),
 ('nerve of head region', 0, 'a nerve in the head', 2, 'cranial_nerve.1', None),
 ('calcareous tooth', 0, 'a tooth in the human mouth', 3, 'tooth.1', None),
 ('nucleus of brain', 0, 'a nucleus (cell cluster) in the brain', 1, '', None),
 ('bodily fluid', 0, 'a fluid in the human body', 4, 'liquid_body_substance.1 -blood_group.1', None),
 ('connective tissue', 0, 'a connective tissue', 1, 'connective_tissue.1', None),
 ('limb joint', 0, 'a joint in an arm or leg', 3, '', None),
]
if __name__ == '__main__':
    W = Writer('medical')
    tot = {}
    for root, np, q, spec in DO:
        if root not in byname: print('no', root); continue
        e = merge(entries(members(spec)) if spec else [], dents(root))
        if root in ('disease', 'cancer', 'syndrome', 'genetic disease', 'nervous system disease'): tot[root] = e
        W.add('disease|' + root, 'Name ' + np, 'body', 'medical.disease', min(q, answerable(e, 5) + 1), e)
    for root, part, np, q, spec, allow in UL:
        if root not in uname: print('no', root); continue
        e = merge(entries(members(spec)) if spec else [], uents(root, part, allow))
        if root in ('bone element', 'muscle organ', 'brain'): tot[root] = e
        W.add('anatomy|' + root, 'Name ' + np, 'body', 'medical.anatomy', min(q, answerable(e, 5) + 1), e)
    n = patterns(W, 'cancer', 'a type of cancer', 'body', 4, tot['cancer'], 'first tok', maxtok=12)
    n += patterns(W, 'syndrome', 'a medical syndrome', 'body', 3, tot['syndrome'], 'first')
    n += patterns(W, 'nervedis', 'a brain or nerve disorder', 'body', 3, tot['nervous system disease'], 'first')
    n += patterns(W, 'genedis', 'a genetic condition', 'body', 3, tot['genetic disease'], 'first tok', maxtok=12)
    n += patterns(W, 'bone', 'a bone', 'body', 4, tot['bone element'], 'first words')
    n += patterns(W, 'muscle', 'a muscle', 'body', 3, tot['muscle organ'], 'first tok')
    n += patterns(W, 'brainpart', 'a part of the brain', 'body', 2, tot['brain'], 'first')
    W.close()
    pickle.dump(tot, open(WORK + '/medsets.pickle', 'wb'))
