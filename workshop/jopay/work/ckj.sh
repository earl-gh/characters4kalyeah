# every check of hero 3 on Jopay: a second tree where the name of hero 3 leads to Jopay. bash ckj.sh ; logs in ../../ckj/ck
H=$(cd "$(dirname $0)/..";pwd);C=$H/../ckj;rm -rf $C;mkdir -p $C/ing/site $C/ck;ln -s $H/nrd $C/nrd;ln -s $H/jum $C/jum;M=__HEROES__/workshop/skill/kalyeah-hero-polish/scripts/measure
for f in core narda drape armpit jopay;do cp $H/jop/site/$f.js $C/ing/site/ 2>/dev/null||cp $H/jop/$f.js $C/ing/site/;done;cp $H/jop/site/jopay.json $C/ing/site/inggo.json
echo "require('./drape.js');require('./jopay.js');globalThis.InggoSet=globalThis.JopaySet;globalThis.InggoHero=class extends JopayHero{fine(){return super.fine('jop')}}" > $C/ing/site/inggo.js
mkdir $C/ing/ck;for f in $H/jop/ck/*.js;do sed "s#'/tmp[^']*w/hero/#'$C/#;s#'/tmp[^']*w/hero'#'$C'#" $f > $C/ing/ck/$(basename $f);done
for f in poke chk fl seam feet facesl open;do sed "s#'/tmp[^']*w/hero/#'$C/#" $H/jop/$f.js > $C/ing/$f.js;done
cd $C/ing;L=../ck
{ for g in idle,jog,run,back crouch,jump,slide;do echo "node ck/slingshot_gap.js ing $g > $L/sg_${g%%,*}.log 2>&1";done;for f in reload_start left_arm shoulder_check;do echo "node ck/$f.js ing > $L/$f.log 2>&1";done
for k in 0 1 2 3;do echo "node ck/cloth_check.js ing $k 4 > $L/cloth_check$k.log 2>&1";echo "node ck/skin_out.js $k 4 > $L/skin_out$k.log 2>&1";echo "node poke.js $k 4 > $L/poke$k.log 2>&1";echo "node ck/bag_check.js ing $k 4 > $L/bag$k.log 2>&1";echo "node chk.js $k 4 > $L/chk$k.log 2>&1";echo "node facesl.js $k 4 > $L/facesl$k.log 2>&1";done; echo "node fl.js j 5 > $L/fl.log 2>&1";echo "node seam.js > $L/seam.log 2>&1";echo "node feet.js > $L/feet.log 2>&1";echo "node open.js ./site/inggo.json > $L/open.log 2>&1"; } | timeout ${T:-900} xargs -P4 -I{} sh -c "{}"
echo done > $L/DONE
