// swift -module-cache-path build/b2/modules tools/b2_plots.swift 8 9 10 11
import AppKit

typealias Row = [String:[Double]]
let names = ["Chick","BeakU","Flip_L","Flip_R","Seal","Nose"]
let labels = ["Chick head","Beak tip","Left flipper tip","Right flipper tip","Seal head","Nose"]
let titles = ["Going home","Out of the doorway","The welcome","The door closes"]
let beats = [[(1,"Trudge"),(44,"Light"),(64,"Hurry")],
             [(1,"Appear"),(14,"Bounds"),(60,"Settle"),(72,"Look up")],
             [(1,"Nuzzle"),(24,"Blink"),(44,"Lift"),(58,"Pat 1"),(71,"Pat 2"),(82,"Rest")],
             [(1,"Look"),(17,"Turn"),(40,"Bounds"),(86,"Walk"),(106,"Sky"),(132,"Hop + wave"),(160,"Pull"),(182,"Shut")]]
func color(_ rgb:Int) -> NSColor {
    NSColor(srgbRed: Double(rgb>>16)/255, green:Double(rgb>>8 & 255)/255,blue:Double(rgb&255)/255,alpha:1)
}
let palette = [0x106A81,0xB25517,0x6658AD,0xAB3E70,0x147860,0x2663AC].map(color)
let ink=color(0x152E40), muted=color(0x506579), rule=color(0xD3DEE3), paper=color(0xF8FAFB)
func label(_ t:String,_ x:Double,_ y:Double,_ size:Double,_ col:NSColor,_ bold:Bool=false,_ align:Double=0) {
    let a=NSAttributedString(string:t,attributes:[.font:NSFont.systemFont(ofSize:size,weight:bold ? .semibold:.regular),.foregroundColor:col])
    a.draw(at:NSPoint(x:x-align*a.size().width,y:y))
}
func line(_ x:Double,_ y:Double,_ X:Double,_ Y:Double,_ c:NSColor,_ w:Double=1) {
    c.setStroke()
    let p=NSBezierPath()
    p.move(to:NSPoint(x:x,y:y)); p.line(to:NSPoint(x:X,y:Y)); p.lineWidth=w
    p.lineCapStyle = .round; p.stroke()
}
func dot(_ x:Double,_ y:Double,_ r:Double,_ c:NSColor) {
    c.setFill();NSBezierPath(ovalIn:NSRect(x:x-r,y:y-r,width:2*r,height:2*r)).fill()
}
func draw(_ s:Int,_ rows:[Row],_ speed:Bool) throws {
    let n=rows.count, count=(s==8 ? 4:6)
    let width=1600, height=(speed ? 254+count*160:202+count/2*418)
    let W=Double(width), H=Double(height)
    let rep=NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:width,pixelsHigh:height,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:0)!
    NSGraphicsContext.saveGraphicsState()
    let ctx=NSGraphicsContext(bitmapImageRep:rep)!
    ctx.cgContext.translateBy(x:0,y:H);ctx.cgContext.scaleBy(x:1,y:-1)
    NSGraphicsContext.current=NSGraphicsContext(cgContext:ctx.cgContext,flipped:true)
    paper.setFill(); NSRect(x:0,y:0,width:W,height:H).fill()
    label("WELCOME HOME     /     SHOT "+String(s)+"     /     "+titles[s-8].uppercased(),56,32,18,palette[0],true)
    label("\(n) FRAMES     •     24 FPS",1544,32,18,muted,true,1)
    label(speed ? "Speed per frame":"Motion paths",54,65,40,ink,true)
    label(speed ? "3D distance since the preceding frame, in scene units. Each trace has its own scale." :
          "Camera view at 960 × 402. Each panel is enlarged to fit. Dots mark individual frames and darken with time.",56,124,21,muted)
    if !speed {
        dot(1330,134,8,ink);dot(1330,134,5,paper);label("Start",1347,121,20,ink)
        dot(1445,134,8,ink);label("End",1462,121,20,ink)
    }
    let left=316.0, right=1537.0
    func tx(_ f:Int)->Double {left+(right-left)*Double(f-1)/Double(n-1)}
    if speed {
        for (f,t) in beats[s-8] {
            let x=tx(f)
            label(t,x,168,18,ink,true)
            line(x,199,x,H-66,rule,1.4)
        }
        let ticks=[1]+Array(stride(from:n>135 ? 20:10,through:n-7,by:n>135 ? 20:10))+[n]
        for f in ticks {
            let x=tx(f)
            label(String(f),x,H-53,18,muted,false,0.5)
            line(x,H-66,x,H-58,muted)
        }
        label("Frame",left-45,H-54,18,ink,true,1)
    }
    for i in 0..<count {
        let p=rows.map{$0[names[i]]!}, c=palette[i]
        if speed {
            var v=[0.0]
            for j in 1..<n {
                var d=0.0
                for k in 0..<3 { let q=p[j][k]-p[j-1][k];d+=q*q }
                v.append(sqrt(d))
            }
            let peak=v.max()!, at=v.firstIndex(of:peak)!+1
            let step=peak>0.1 ? 0.05:0.01
            let bound=ceil(peak/step)*step
            let y=Double(i)*160+348
            label(labels[i],56,y-95,24,c,true)
            label(String(format:"%.4f at f%d",peak,at),56,y-56,18,muted)
            label(String(format:"%.2f",bound),left-16,y-132,16,muted,false,1)
            label("0",left-16,y-10,16,muted,false,1)
            line(left,y-122,right,y-122,rule)
            line(left,y,right,y,muted)
            let yy=v.map{y-122*$0/bound}
            for j in 1..<n {
                line(tx(j),yy[j-1],tx(j+1),yy[j],c,2.7)
                dot(tx(j+1),yy[j],1.9,c)
            }
            dot(tx(at),yy[at-1],6,c)
        } else {
            let x=56.0+Double(i%2)*770, y=185.0+Double(i/2)*418
            line(x,y,x+714,y,rule,1.5)
            label(labels[i],x,y+16,24,c,true)
            let u=p.map{$0[3]}, v=p.map{$0[4]}
            let dx=u.max()!-u.min()!, dy=v.max()!-v.min()!
            label(String(format:"%.1f × %.1f px",dx,dy),x+714,y+20,18,muted,false,1)
            let scale=min(674/max(dx,0.01),290/max(dy,0.01))
            let midX=u.min()!+dx/2, midY=v.min()!+dy/2
            let X=u.map{x+357+($0-midX)*scale},Y=v.map{y+224+($0-midY)*scale}
            for j in 1..<n {
                let shade=c.blended(withFraction:0.68*(1-Double(j)/Double(n-1)),of:paper)!
                line(X[j-1],Y[j-1],X[j],Y[j],shade,2.6)
                dot(X[j],Y[j],3.6,shade)
            }
            dot(X[0],Y[0],8,ink);dot(X[0],Y[0],5,paper)
            dot(X[n-1],Y[n-1],8,ink)
        }
    }
    NSGraphicsContext.restoreGraphicsState()
    let path="renders/b2/s\(s)_"+(speed ? "speed":"arcs")+".png"
    try rep.representation(using:.png,properties:[:])!.write(to:URL(fileURLWithPath:path))
}
for arg in CommandLine.arguments.dropFirst() {
    let s=Int(arg)!
    let data=try Data(contentsOf:URL(fileURLWithPath:"build/b2/s\(s)_paths.json"))
    let rows=try JSONDecoder().decode([Row].self,from:data)
    try draw(s,rows,false)
    try draw(s,rows,true)
}
