# only the long locks anew, then the game file and the pictures
cp t/net_q.npz ha_q.npz; cp t/net_lo.pkl ha_lo.pkl; python3 hairwisp.py ha && python3 hairo.py ha paint && bash full3.sh && bash pb.sh; echo HLOK
