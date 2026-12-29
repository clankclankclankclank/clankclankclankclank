import AppKit
// usage: glyph <font.woff2> <wght> <wdth> <size> <tracking> <text>  -> prints "advance<TAB>path"
let a=CommandLine.arguments
let d=try! Data(contentsOf:URL(fileURLWithPath:a[1]))
guard let descs=CTFontManagerCreateFontDescriptorsFromData(d as CFData) as? [CTFontDescriptor], let f0=descs.first else{print("nofont");exit(1)}
let v=[0x77676874:Double(a[2])!,0x77647468:Double(a[3])!] as [Int:Double]
let desc=CTFontDescriptorCreateCopyWithAttributes(f0,[kCTFontVariationAttribute:v] as CFDictionary)
let f=CTFontCreateWithFontDescriptor(desc,CGFloat(Double(a[4])!),nil)
let s=NSAttributedString(string:a[6],attributes:[.font:f,.kern:Double(a[5])!])
let line=CTLineCreateWithAttributedString(s);var out=""
for r in CTLineGetGlyphRuns(line) as! [CTRun]{let n=CTRunGetGlyphCount(r);var g=[CGGlyph](repeating:0,count:n),p=[CGPoint](repeating:.zero,count:n);CTRunGetGlyphs(r,CFRange(),&g);CTRunGetPositions(r,CFRange(),&p)
 let rf=(CTRunGetAttributes(r) as NSDictionary)[kCTFontAttributeName] as! CTFont
 for i in 0..<n{guard let c=CTFontCreatePathForGlyph(rf,g[i],nil) else{continue};let q=p[i];func m(_ z:CGPoint)->String{String(format:"%.1f %.1f",z.x+q.x,-z.y)}
  c.applyWithBlock{e in let k=e.pointee.points;switch e.pointee.type{case .moveToPoint:out+="M"+m(k[0]);case .addLineToPoint:out+="L"+m(k[0]);case .addQuadCurveToPoint:out+="Q"+m(k[0])+" "+m(k[1]);case .addCurveToPoint:out+="C"+m(k[0])+" "+m(k[1])+" "+m(k[2]);default:out+="Z"}}}}
print(String(format:"%.1f",CTLineGetTypographicBounds(line,nil,nil,nil))+"\t"+out)
