import sys, json, re, openpyxl
import os
RAIZ=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
sys.path.insert(0,os.path.join(RAIZ,'py'))
from docflow import mover
mover.TEMPLATE=os.path.join(RAIZ,'model','mover_relatorio_template_v3.xlsx')
wb=openpyxl.load_workbook(mover.TEMPLATE)
def cells(ws,rg):
    x=ws[rg]
    if not isinstance(x,tuple): return [x.coordinate]
    return [c.coordinate for row in x for c in (row if isinstance(row,tuple) else (row,))]
def ajuda(aba,cel):
    for dv in wb[aba].data_validations.dataValidation:
        for rg in str(dv.sqref).split():
            if cel in cells(wb[aba],rg):
                t=(dv.prompt or '').replace('_x000a_','\n').replace('*','').strip()
                return re.sub(r'\n{2,}','\n',t)
    return ''
campos={}
for f in mover.FIELDS:
    a=ajuda(f['aba'],f['cel'])
    campos[f['key']]=dict(rotulo=f['rotulo'],tipo=f['tipo'],grupo=f['grupo'],ajuda=a)
L=mover.listas()
unid=dict(loc=ajuda('DADOS CADASTRAIS','A13'),atv=ajuda('DADOS CADASTRAIS','B13'))
out=dict(campos=campos,listas=L,checks=[[r,k] for r,k in mover.CHECKS],ufs=mover.UFS,cats_af=mover.CATS_AF,maxUnidades=16,unidades=unid)
open(os.path.join(RAIZ,'mover-schema.js'),'w',encoding='utf-8').write('const MVS = '+json.dumps(out,ensure_ascii=False,indent=1)+';\n')
print(len(campos), L['anos'], len(L['tec']), len(L['mtm']))
