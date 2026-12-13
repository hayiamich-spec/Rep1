"""Fix source EPITOME original split leakage without altering TAU or raw corpus."""
from pathlib import Path
path=Path('/tmp/tau_data_prepare_20261213.py')
s=path.read_text(encoding='utf-8')
needle='def split_intents(items):'
insert="""def split_epitome(epi):
 all_ids=sorted({r['group'] for records in epi.values() for r in records})
 rng=np.random.default_rng(SEED);rng.shuffle(all_ids)
 n=len(all_ids);ntrain=int(n*.8);nval=int(n*.1)
 mapping={g:('train' if i<ntrain else 'validation' if i<ntrain+nval else 'test') for i,g in enumerate(all_ids)}
 overlap={}
 for task,records in epi.items():
  orig={sp:{r['group'] for r in records if r['split']==sp} for sp in ('train','validation','test')}
  overlap[task]={'train_validation':len(orig['train'] & orig['validation']),'train_test':len(orig['train'] & orig['test']),'validation_test':len(orig['validation'] & orig['test'])}
  for r in records:
   r['original_split']=r['split'];r['split']=mapping[r['group']]
 return {'unique_dialogue_groups':n,'source_group_overlap_counts':overlap,'method':'EPITOME grouped by original dialogue ID before 80/10/10 split'}
 
"""
assert needle in s
s=s.replace(needle,insert+needle)
before='source,manifest=load(); epi,intents,audit,label_counts=parse(source);split_intents(intents)'
assert before in s
s=s.replace(before,before+'; epi_split_audit=split_epitome(epi)')
before2="summary={'import_manifest':manifest,'parse_counts':dict(audit)"
assert before2 in s
s=s.replace(before2,"summary={'epitome_split_audit':epi_split_audit,'import_manifest':manifest,'parse_counts':dict(audit)")
path.write_text(s,encoding='utf-8')
print('EPITOME leakage-safe split patch applied')
