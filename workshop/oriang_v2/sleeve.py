"""the two pushed up sleeves alone, anew in parts.pkl: finer rows, rounder folds"""
import pickle,bodyo as B
K=pickle.load(open('parts.pkl','rb'))
for q in 'lr':
    o=K['P']['psl_'+q];n=B.psleeve(q,K['P']['arm_'+q]);print(q,o[0].shape,n[0].shape,[type(x).__name__ for x in n],o[3].sum(1).min(),n[3].sum(1).min());K['P']['psl_'+q]=n
pickle.dump(K,open('parts.pkl','wb'))
