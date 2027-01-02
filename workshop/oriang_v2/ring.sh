# all views round the head, four at a time in one browser each
node round360.js 0:0 25:0 -25:0 50:0 & node round360.js -50:0 75:0 -75:0 0:-30 & node round360.js 100:0 -100:0 45:-25 & node round360.js -45:-25 135:0 -135:0 & wait
