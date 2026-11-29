---
title:
  en: "One Part Number, Two Brands, Seven Dollars Apart"
  kr: "같은 부품 번호, 두 브랜드, 7달러 차이"
  es: "Un mismo número de pieza, dos marcas, siete dólares de diferencia"
seo_title:
  en: "Engine Mount Listings Compared: 24 Parts and the Quantity Field"
seo_desc:
  en: "Twenty-four engine mounts from $11.99 to $249.99. Two brands sell part number 2142 at prices $7.00 apart, and the field that changes what a price means is the one nobody reads."
slug: engine-mount-listing-field-guide
key_fact:
  en: "**A bare engine mount bracket and a complete mount with a rubber bushing can carry the identical manufacturer's part number.** Anchor Industries and Classic Performance both list part number 2142 as a complete rubber mount, sold individually, fitting the same front driver and passenger side — at $11.99 and $18.99. That is $7.00 for the same number."
fun_fact:
  en: "**The same part number 2329 is a $14.99 rubber mount at Anchor and a $125.99 polyurethane block mount at UMI Performance — 8.4 times the price.** The number is not a promise that you are comparing like with like."
category: Engine
vehicle: truck
vehicle_also: [suv, sedan, sports-car]
status: published
published: 2026-11-23
last_updated: 2026-11-23
---

# One Part Number, Two Brands, Seven Dollars Apart

## EN

**Twenty-four engine mounts, $11.99 to $249.99, and the thing that decides what the price
means is a field almost nobody reads.** Every listing here publishes a `Quantity` field.
Twelve read `Sold individually.`, eight read `Sold as a pair.` and four read `Sold as a
kit.` The price sits above that line with no per-unit figure beside it, so two mounts
twenty dollars apart can be forty dollars apart per corner, and one of them can be missing
the bushing entirely.

**Every price and every spec value below was read from the product's own spec block and
its own price element on the live Summit Racing listing on 23 November 2026.** Prices
move and stock moves with them. The field structure described here changes far less often.

### The same number, two brands, $7.00 apart

Anchor Industries and Classic Performance both publish a part number **2142**. Read their
listings side by side and they describe the same object almost line for line:

| Field | Anchor Industries 2142 | Classic Performance 2142 |
|---|---|---|
| Price | **$11.99** | **$18.99** |
| Motor Mount Style | Complete mount | Complete mount |
| Attachment style | Bolt-in | Bolt-in |
| Bushing Material | Rubber | Rubber |
| Bushing Color | Black | Black |
| Bracket Included | Yes | Yes |
| Transmission Mount Included | No | No |
| Quantity | Sold individually. | Sold individually. |
| Notes | Fits the front driver and passenger side. | Fits the front driver and passenger side. |

They agree on every field that describes the part itself. Style, attachment, bushing
material, bushing colour, bracket inclusion, transmission-mount inclusion, the unit of sale
and the fitment note are word for word identical. What differs is the brand, the two part
numbers, the price — and the bracket's material and colour, which Classic Performance
publishes as `Steel` and `Black` and Anchor Industries does not publish at all.

So the dearer listing tells you more — an extra $7.00 buys two populated fields and a brand
name, and nothing in either listing establishes that the two objects come off the same
production line. It establishes only that a seller chose the number 2142 twice.

That is the reason to read past the part number. A number is unique within a brand's own
catalogue. It is not unique across a marketplace, and nothing on these pages enforces that
it should be.

### Where the same number is not the same part at all

The 2142 pair is the mild case. The number **2329** appears twice here and the two parts
share almost nothing:

| Field | Anchor Industries 2329 | UMI Performance 2329 |
|---|---|---|
| Price | **$14.99** | **$125.99** |
| Motor Mount Style | Complete mount | Block mount |
| Bushing Material | Rubber | Polyurethane |
| Bracket Included | Yes | Yes |
| Quantity | Sold individually. | **Sold as a pair.** |

That is **8.4 times the price** for a different style, a different bushing material and a
different unit of sale. Neither listing is wrong. They are different products that happen
to share a number, marketed to people solving different problems — a factory replacement
for a worn rubber mount against a performance part that holds the engine more rigidly.

If you shop by part number alone you can land on either one. Two of the three fields that
differ are the ones that decide whether the part is what you want.

### The `Quantity` field is what makes the prices comparable

Twelve of these twenty-four are `Sold individually.` Eight are `Sold as a pair.` Four are
`Sold as a kit.` The price column does not say which. Here is the pair set with the
division done, because the listing does not do it for you:

| Part | Price | Per mount |
|---|---|---|
| Classic Performance CPP5557SMF-SB | $68.99 | **$34.49** |
| Auto Metal Direct W-995 | $79.99 | **$39.99** |
| UMI Performance 2329 | $125.99 | **$62.99** |
| Summit Racing SUM-7731100 | $169.99 | **$85.00** |
| Classic Performance 6372MP-SM | $189.99 | **$95.00** |
| Hinson Motorsports 4050 | $208.99 | **$104.50** |
| Hinson Motorsports 4051 | $208.99 | **$104.50** |
| Summit Racing SUM-7731103 | $249.99 | **$125.00** |

The spread on this table is $34.49 to $125.00 per mount, which is not how it reads at a
glance. Sorted by the listed price the ranking is the same, because every row here happens
to be a pair — but put a pair against a single and the order inverts. The most expensive
single mount in the set is the $46.99 OER bracket. The cheapest pair is $68.99, and it is
two mounts for $34.49 each. **Sort by the price column across mixed quantities and you are
comparing different amounts of hardware.**

The four kit listings — the UMI 90071 at $98.99, the Classic Performance LS1-KU-P at
$159.99, the UMI 4008-B at $170.99 and the QA1 7740-374 at $185.99 — cannot be converted
this way at all. `Sold as a kit.` does not state how many mounts are in the kit or what
else is in the box, and none of the four publishes that count in any other field. **A
price per mount cannot be derived for a kit from what these listings publish.**

### Seven listings do not say what the bushing is made of

`Bushing Material` is the field most people buy on, and it is absent from seven of the
twenty-four:

| Style | Price | Listing |
|---|---|---|
| Motor mount plate | $169.99 | Summit Racing SUM-7731100 |
| Block mount | $249.99 | Summit Racing SUM-7731103 |
| Frame pad | $25.07 | Hooker Clamshell 71221004HKR |
| Block mount | $46.99 | OER 332648 |
| Frame pad | $189.99 | Classic Performance 6372MP-SM |
| Complete mount | $185.99 | QA1 7740-374 |
| Frame pad | $68.99 | Classic Performance CPP5557SMF-SB |

Two of those seven are among the four most expensive parts in the whole set. Paying more
does not buy a populated bushing field.

For the seventeen that do publish it, the values are `Rubber` on eight, `Polyurethane` on
seven, `Steel` on one and `Urethane/Stainless steel` on one. Note the last two: `Steel` is
not a bushing material in the sense the other values use the term, and
`Urethane/Stainless steel` is two materials in one field. The vocabulary is not controlled,
so a value matching does not mean the parts match.

### `Bracket Included: Yes` does not mean the bracket is included

Five listings read `Bracket Included: No`, and four of those five are `Insert` style —
exactly what you would expect, because an insert is the rubber or polyurethane element
that goes into a bracket you already own. The fifth is a `Frame pad` at $79.99.

The trap is the other direction. Seven listings read `Bracket Included: Yes` **and publish
no `Bushing Material`** — including every one of the style values `Motor mount plate`,
`Block mount` and `Frame pad` that appears without a bushing field. A frame pad with a
bracket and no stated bushing is ambiguous on the one question the buyer has: whether the
vibrating element is part of the box or is something you supply.

The Hooker Clamshell listing resolves it in prose rather than in a field. Its `Notes` read
`Does not include insert. Requires use of aftermarket insert.` That is the only listing in
the set where a missing bushing is explained, and it is explained in a free-text field
that no filter searches.

### What this changes about buying one

Four things, in order of how much money they move:

1. **Read `Quantity` before you compare any two prices.** Twelve here are each, eight are
   pairs, four are kits. Halve the pairs before ranking them, and treat the kits as
   unrankable.
2. **Read `Motor Mount Style` before you trust a shared part number.** `Complete mount`,
   `Block mount`, `Insert`, `Frame pad` and `Motor mount plate` describe five different
   objects. Two of them can carry the same number at an 8.4× price difference.
3. **Treat an absent `Bushing Material` as unknown, not as rubber.** Seven listings leave
   it out, and the two most expensive of those are $249.99 and $189.99. An absent field is
   not a cheap part.
4. **Check the `Notes` field for what the structured fields omit.** The one listing that
   explains its own missing insert says so in prose.

None of the twenty-four publishes a durometer, a load rating, a deflection figure or a
torque specification. If you need a hardness number to match a pair, the listing will not
give it to you and this article will not invent one.

### No torque figure is quoted anywhere in this article

Because a tightening torque belongs to the vehicle — the bolt, the thread, the frame
rail — and not to the mount. None of the twenty-four listings publishes one, and no
manufacturer figure was consulted for this piece. Use the vehicle's own service
information.

### Which mount to buy

Twenty-four mounts, five object types and one repeated part number — the decision
is make-or-break on two fields.

- **Replacing a failed factory mount with the same thing:** the **Anchor
  Industries 2142 at $11.99** over the **Classic Performance 2142 at $18.99**.
  Same number, same application, **$7.00** apart, both complete rubber mounts
  sold individually. That is the cheapest defensible purchase in the set.
- **Wanting a polyurethane upgrade:** the **UMI Performance 2329 at $125.99
  for a pair — $62.99 each** — against the **Anchor 2329 at $14.99 for one**,
  a rubber mount. Per mount that is **4.2 times**, not 8.4; the rest of the
  sticker gap is the UMI being sold as a pair. Both are block-versus-rubber
  differences the shared number hides, and the price is the only warning you
  get.
- **Fitting an insert into a bracket you already own:** an `Insert`-style part.
  Four of the five `Bracket Included: No` listings are inserts, which is the
  consistent answer in the set.
- **What to skip:** the two most expensive listings with no `Bushing Material`
  at all — the **Summit SUM-7731103 at $249.99** and the **Classic Performance
  6372MP-SM at $189.99**. Both read `Bracket Included: Yes` and neither says
  what the vibrating element is made of, which is the one question a mount buyer
  has. An absent field is not evidence of a cheap part, and at these prices it
  is the reason to keep reading.
- **Before you order two:** read `Quantity`. Twelve are sold each, eight as
  pairs, four as kits. Halve the pairs before ranking them — the per-mount
  table above runs **$34.49 to $125.00** for exactly that reason — and treat
  the four kits as unrankable, because no quantity note converts them.

### What we could not verify

No. An engine mount is a bracket and a bushing. It holds the engine in the chassis; it has
no part in exhaust routing, fuel metering or evaporative control. None of these twenty-four
listings carries a CARB or Executive Order field, and changing a worn mount for a new one
of any style does not change a vehicle's emissions status.

## Sources

Every price and spec field was read from the product's own page on the live Summit Racing
site on **23 November 2026**, from that listing's spec block and its own price element
rather than from search-result text. The population came from
["engine mount"](https://www.summitracing.com/search?keyword=engine+mount) (**25 product
links** on the first page), and the twenty-four below are the ones whose `Part Type` reads
`Motor Mounts and Inserts`. One listing appeared twice in the search results and is counted
once.

- [Anchor Industries 2142](https://www.summitracing.com/part/anchor-industries/2142/2029933)
  — $11.99, complete mount, rubber, sold individually.
- [Anchor Industries 2282](https://www.summitracing.com/part/anchor-industries/2282/2029984)
  — $11.99, complete mount, rubber, sold individually.
- [Anchor Industries 2329](https://www.summitracing.com/part/anchor-industries/2329/2030016)
  — $14.99, complete mount, rubber, sold individually.
- [Anchor Industries 2292](https://www.summitracing.com/part/anchor-industries/2292/2029993)
  — $15.99, complete mount, rubber, sold individually.
- [Anchor Industries 2285](https://www.summitracing.com/part/anchor-industries/2285/2029987)
  — $16.99, complete mount, rubber, sold individually.
- [Classic Performance 2142](https://www.summitracing.com/part/classic-performance/2142/1596133)
  — $18.99, complete mount, rubber, steel bracket, sold individually.
- [Hooker Clamshell 71221004HKR](https://www.summitracing.com/part/hooker-headers/71221004hkr/3661152)
  — $25.07, frame pad, no bushing field, sold individually, insert not included.
- [Anchor Industries 2257](https://www.summitracing.com/part/anchor-industries/2257/2029968)
  — $25.99, complete mount, rubber, sold individually.
- [Hooker Blackheart 71221014HKR](https://www.summitracing.com/part/hooker-headers/71221014hkr/4385644)
  — $29.44, insert, polyurethane, bracket not included, sold individually.
- [Hooker Blackheart 71221016HKR](https://www.summitracing.com/part/hooker-headers/71221016hkr/4385646)
  — $31.62, insert, polyurethane, bracket not included, sold individually.
- [Anchor Industries 2909](https://www.summitracing.com/part/anchor-industries/2909/2030527)
  — $31.99, complete mount, rubber, sold individually.
- [OER 332648](https://www.summitracing.com/part/oer/332648/1802426)
  — $46.99, block mount, no bushing field, sold individually.
- [Classic Performance CPP5557SMF-SB](https://www.summitracing.com/part/classic-performance/cpp5557smf-sb/3843765)
  — $68.99, frame pad, no bushing field, **sold as a pair**.
- [Auto Metal Direct W-995](https://www.summitracing.com/part/auto-metal-direct/w-995/2333547)
  — $79.99, frame pad, steel bushing, bracket not included, **sold as a pair**.
- [UMI Performance 90071](https://www.summitracing.com/part/umi-performance/90071/7082103)
  — $98.99, complete mount, polyurethane, **sold as a kit**.
- [UMI Performance 2329](https://www.summitracing.com/part/umi-performance/2329/6917927)
  — $125.99, block mount, polyurethane, **sold as a pair**.
- [Classic Performance LS1-KU-P](https://www.summitracing.com/part/classic-performance/ls1-ku-p/2678113)
  — $159.99, block mount, polyurethane, **sold as a kit**.
- [Summit Racing SUM-7731100](https://www.summitracing.com/part/summit-racing/sum-7731100/2838392)
  — $169.99, motor mount plate, no bushing field, **sold as a pair**.
- [UMI Performance 4008-B](https://www.summitracing.com/part/umi-performance/90072/7695748)
  — $170.99, complete mount, polyurethane, **sold as a kit**.
- [QA1 7740-374](https://www.summitracing.com/part/qa1/7740-374/7204961)
  — $185.99, complete mount, no bushing field, **sold as a kit**.
- [Classic Performance 6372MP-SM](https://www.summitracing.com/part/classic-performance/6372mp-sm/3036848)
  — $189.99, frame pad, no bushing field, **sold as a pair**.
- [Hinson Motorsports 4050](https://www.summitracing.com/part/hinson-motorsports-inc/4050/3595768)
  — $208.99, insert, polyurethane, bracket not included, **sold as a pair**.
- [Hinson Motorsports 4051](https://www.summitracing.com/part/hinson-motorsports-inc/4051/3595769)
  — $208.99, insert, urethane/stainless steel, bracket not included, **sold as a pair**.
- [Summit Racing SUM-7731103](https://www.summitracing.com/part/summit-racing/sum-7731103/3057105)
  — $249.99, block mount, no bushing field, **sold as a pair**.

Notes on method:

- **"No bushing field" means the field is absent from the listing,** not that the part has
  no bushing and not that the value was inferred from the style. The column is reported as
  observed across these twenty-four parts.
- **Per-mount figures are the listed price divided by two,** applied only to rows whose
  `Quantity` reads `Sold as a pair.` No division is applied to a kit, because no kit states
  its contents.
- **The 8.4× ratio is $125.99 divided by $14.99** — two sticker prices, both taken the
  same day from the same site on listings sharing a manufacturer's part number. It is
  not a per-mount ratio: the UMI is sold as a pair, the Anchor individually, so the
  like-for-like figure is 4.2×.
- **No claim that twenty-four parts represent the category.** One search page was read;
  this is a sample, and the spreads quoted are the spreads of this sample.
- **No durometer, load rating, deflection or torque figure is published for any part
  here,** and none is quoted in this article.

## KR

**엔진 마운트 24종, 가격은 11.99달러에서 249.99달러입니다. 그런데 그 가격이 무엇을 뜻하는지를
결정하는 항목은 거의 아무도 읽지 않는 칸입니다.** 이 24개 리스팅에는 모두 `Quantity` 항목이
있습니다. 12개는 `Sold individually.`(개당), 8개는 `Sold as a pair.`(한 쌍), 4개는
`Sold as a kit.`(키트)입니다. 가격은 그 줄 위에 표시될 뿐 개당 가격은 어디에도 적혀 있지
않습니다.

**아래의 모든 가격과 사양 값은 2026년 11월 23일 라이브 Summit Racing 리스팅의 사양 블록과
가격 요소에서 직접 읽은 것입니다.** 가격은 움직입니다. 여기서 설명하는 항목 구조는 훨씬 덜
자주 바뀝니다.

### 같은 번호, 두 브랜드, 7달러 차이

Anchor Industries와 Classic Performance는 둘 다 부품 번호 **2142**를 표기합니다. 나란히 놓고
읽으면 거의 같은 물건을 설명합니다. 부품 자체를 설명하는 항목은 모두 일치합니다 —
`Complete mount`, `Bolt-in`, 고무 부싱, 블랙, 브래킷 포함, 트랜스미션 마운트 미포함, 개별
판매, 그리고 "Fits the front driver and passenger side"라는 동일한 비고까지.

다른 것은 브랜드, 두 개의 부품 번호, 가격 — 그리고 브래킷 재질과 색상입니다. Classic
Performance는 `Steel`과 `Black`을 표기하지만 Anchor Industries는 아예 표기하지 않습니다.
**11.99달러와 18.99달러, 7달러 차이입니다.**

비싼 쪽이 두 항목을 더 알려주는 것입니다. 다만 어느 리스팅도 두 물건이 같은 생산 라인에서
나왔다고 밝히지 않습니다. 판매자가 2142라는 번호를 두 번 골랐다는 사실만 밝힙니다.

부품 번호는 한 브랜드의 카탈로그 안에서만 유일합니다. 마켓플레이스 전체에서 유일하지 않고,
이 페이지들 어디에도 그렇게 강제하는 장치는 없습니다.

### 같은 번호가 전혀 다른 부품일 때

번호 **2329**는 여기서 두 번 나오는데, 두 부품은 거의 겹치지 않습니다. Anchor의 2329는
**14.99달러**의 고무 `Complete mount`이고, UMI Performance의 2329는 **125.99달러**의
폴리우레탄 `Block mount`입니다. **가격은 8.4배**이고, 판매 단위는 개당과 한 쌍으로 다릅니다.

어느 쪽도 틀리지 않았습니다. 같은 번호를 우연히 공유한 다른 제품이고, 서로 다른 문제를 푸는
사람에게 팔립니다. 마모된 고무 마운트의 순정 대체품과, 엔진을 더 단단히 잡아주는 성능 부품의
차이입니다. 부품 번호만 보고 고르면 둘 중 아무 쪽에나 도착할 수 있습니다.

### `Quantity` 항목이 가격을 비교 가능하게 만듭니다

가격 칸에는 개당인지 한 쌍인지 적혀 있지 않습니다. 한 쌍짜리 8종의 나눗셈을 대신 해두면
이렇습니다 — 68.99달러는 개당 34.49달러, 125.99달러는 62.99달러, 189.99달러는 95.00달러,
249.99달러는 125.00달러입니다. **개당으로 보면 34.49달러에서 125.00달러까지 퍼집니다.**

개별 판매와 한 쌍을 섞어 놓고 가격 칸으로 정렬하면 서로 다른 수량의 하드웨어를 비교하게
됩니다. 이 세트에서 가장 비싼 낱개는 46.99달러짜리 OER 브래킷이고, 가장 싼 한 쌍은 68.99달러
다. 그런데 그 한 쌍은 개당 34.49달러입니다.

키트 4종 — UMI 90071(98.99달러), Classic Performance LS1-KU-P(159.99달러), UMI
4008-B(170.99달러), QA1 7740-374(185.99달러) — 은 이렇게 환산할 수 없습니다.
`Sold as a kit.`은 마운트가 몇 개인지, 상자에 무엇이 더 들어 있는지 밝히지 않고, 네 리스팅
어디에도 그 수량이 다른 항목으로 적혀 있지 않습니다.

### 24종 중 7종은 부싱 재질을 밝히지 않습니다

`Bushing Material`은 대부분의 사람이 구매 판단에 쓰는 항목인데, 24종 중 7종에 없습니다. 그중
둘은 세트에서 가장 비싼 축에 속합니다 — 249.99달러와 189.99달러입니다. **더 비싸다고 해서
부싱 항목이 채워지는 것은 아닙니다.**

값이 있는 17종의 값은 `Rubber` 8종, `Polyurethane` 7종, `Steel` 1종,
`Urethane/Stainless steel` 1종입니다. 마지막 둘을 보십시오. `Steel`은 다른 값들이 쓰는 의미의
부싱 재질이 아니고, `Urethane/Stainless steel`은 두 재질을 한 칸에 넣은 것입니다. 어휘가
통제되어 있지 않으므로 값이 같다고 해서 부품이 같다는 뜻은 아닙니다.

`Bracket Included: Yes`라고 해서 브래킷이 포함된다는 뜻도 아닙니다. **`Bracket Included: Yes`
이면서 `Bushing Material`이 없는 리스팅이 7종**입니다. 브래킷은 있고 부싱은 표기되지 않은
`Frame pad`는 구매자의 유일한 질문 — 진동을 흡수하는 요소가 상자에 들어 있는지 — 에 대해
답하지 않습니다.

이 세트에서 자기 삽입재가 빠졌다고 설명하는 리스팅은 Hooker Clamshell 하나뿐이고, 그 설명은
어떤 필터도 검색하지 않는 자유 서술 `Notes` 칸에 들어 있습니다.

### 구매 전에 확인할 네 가지

1. **두 가격을 비교하기 전에 `Quantity`를 먼저 읽으십시오.** 개당 12종, 한 쌍 8종, 키트
   4종입니다. 한 쌍은 반으로 나눈 뒤 순위를 매기고, 키트는 순위를 매길 수 없는 것으로
   취급하십시오.
2. **부품 번호를 믿기 전에 `Motor Mount Style`을 읽으십시오.** `Complete mount`,
   `Block mount`, `Insert`, `Frame pad`, `Motor mount plate`는 서로 다른 다섯 가지 물건입니다.
3. **`Bushing Material`이 없다면 고무가 아니라 '알 수 없음'으로 취급하십시오.** 빠진 항목은
   싼 부품이라는 뜻이 아닙니다.
4. **구조화된 항목이 빠뜨린 내용은 `Notes`에서 확인하십시오.**

이 24종 어디에도 듀로미터, 하중 등급, 처짐량, 토크 값은 실려 있지 않습니다. 짝을 맞추는 데
경도 수치가 필요하다면 리스팅이 알려주지 않으며, 이 글도 그 수치를 만들어내지 않습니다.

이 기사 어디에도 토크 값을 적지 않았습니다. 체결 토크는 마운트가 아니라 차량 — 볼트, 나사산,
프레임 레일 — 에 속하기 때문입니다. 차량 자체의 정비 정보를 사용하십시오.

배기가스 규정과는 무관합니다. 엔진 마운트는 브래킷과 부싱입니다. 배기 경로, 연료 계량,
증발가스 제어에 관여하지 않으며, 이 24종 어디에도 CARB나 EO 항목이 없습니다.

## ES

**Veinticuatro soportes de motor, de 11,99 a 249,99 dólares, y lo que decide qué significa el
precio es un campo que casi nadie lee.** Todos los anuncios de esta comparación publican un
campo `Quantity`. Doce dicen `Sold individually.` (por unidad), ocho dicen `Sold as a pair.`
(por pareja) y cuatro dicen `Sold as a kit.` (por kit). El precio aparece encima de esa línea
sin ninguna cifra por unidad al lado.

**Todos los precios y valores de estas especificaciones se leyeron del bloque de
especificaciones y del elemento de precio del anuncio en vivo de Summit Racing el 23 de
noviembre de 2026.** Los precios se mueven. La estructura de campos que se describe aquí
cambia mucho menos.

### El mismo número, dos marcas, 7,00 dólares de diferencia

Anchor Industries y Classic Performance publican ambos el número de pieza **2142**. Leídos
lado a lado, describen casi el mismo objeto: `Complete mount`, `Bolt-in`, buje de caucho,
negro, soporte incluido, soporte de transmisión no incluido, venta por unidad, y la misma
nota "Fits the front driver and passenger side". Coinciden en todos los campos que describen
la pieza en sí.

No coinciden la marca, los dos números de pieza, el precio — y el material y el color del
soporte, que Classic Performance publica como `Steel` y `Black` y Anchor Industries no
publica en absoluto: **11,99 y 18,99 dólares.**

El más caro informa dos campos más. Ninguno de los dos anuncios establece que las dos piezas
salgan de la misma línea de producción; solo establece que un vendedor eligió el número 2142
dos veces.

Un número de pieza es único dentro del catálogo de una marca. No es único en todo un
mercado, y nada en estas páginas obliga a que lo sea.

### Donde el mismo número no es la misma pieza

El número **2329** aparece dos veces y las dos piezas casi no comparten nada: el 2329 de
Anchor es un `Complete mount` de caucho de **14,99 dólares**; el 2329 de UMI Performance es
un `Block mount` de poliuretano de **125,99 dólares**. **8,4 veces el precio**, con distinto
estilo, distinto buje y distinta unidad de venta.

Ninguno de los dos anuncios está mal. Son productos diferentes que comparten un número y se
venden a personas que resuelven problemas distintos: el reemplazo de un soporte de caucho
desgastado frente a una pieza de competición que sujeta el motor con más rigidez.

### El campo `Quantity` es lo que hace comparables los precios

Doce de los veinticuatro son por unidad, ocho por pareja y cuatro por kit, y la columna del
precio no lo dice. Con la división hecha por pareja, el conjunto va de **34,49 a 125,00
dólares por soporte** (68,99 → 34,49; 125,99 → 62,99; 189,99 → 95,00; 249,99 → 125,00).

Ordenar por la columna del precio mezclando unidades compara cantidades distintas de
hardware. El soporte suelto más caro del conjunto es el OER de 46,99 dólares; la pareja más
barata es de 68,99 dólares, y son dos soportes a 34,49 cada uno.

Los cuatro kits — UMI 90071 (98,99), Classic Performance LS1-KU-P (159,99), UMI 4008-B
(170,99) y QA1 7740-374 (185,99) — no se pueden convertir así. `Sold as a kit.` no indica
cuántos soportes incluye ni qué más hay en la caja, y ninguno de los cuatro publica ese
número en otro campo.

### Siete de los veinticuatro no dicen de qué es el buje

`Bushing Material` falta en siete de los veinticuatro, y dos de esos siete están entre los
más caros del conjunto: 249,99 y 189,99 dólares. **Pagar más no llena ese campo.**

De los diecisiete que sí lo publican, ocho son `Rubber`, siete `Polyurethane`, uno `Steel` y
uno `Urethane/Stainless steel`. Los dos últimos importan: `Steel` no es un material de buje
en el sentido que usan los demás valores, y `Urethane/Stainless steel` mete dos materiales en
un solo campo. El vocabulario no está controlado, así que coincidir en el valor no significa
que las piezas coincidan.

Tampoco `Bracket Included: Yes` garantiza que el soporte venga incluido en el sentido que
importa: **siete anuncios dicen `Yes` y no publican `Bushing Material`**. Un `Frame pad` con
soporte y sin buje declarado no responde a la única pregunta del comprador. El único anuncio
del conjunto que explica su propia pieza faltante es el Hooker Clamshell, y lo hace en el
campo de texto libre `Notes`: `Does not include insert. Requires use of aftermarket insert.`

### Cuatro cosas que cambian la compra

1. **Lea `Quantity` antes de comparar dos precios.** Doce por unidad, ocho por pareja, cuatro
   por kit. Divida las parejas antes de ordenarlas y trate los kits como no comparables.
2. **Lea `Motor Mount Style` antes de confiar en un número de pieza compartido.**
   `Complete mount`, `Block mount`, `Insert`, `Frame pad` y `Motor mount plate` son cinco
   objetos distintos.
3. **Un `Bushing Material` ausente es desconocido, no caucho.** Siete anuncios lo omiten.
4. **Revise `Notes` para lo que omiten los campos estructurados.**

Ninguno de los veinticuatro publica durómetro, capacidad de carga, deflexión ni par de
apriete. Si necesita una dureza para emparejar dos soportes, el anuncio no se la va a dar y
este artículo no la va a inventar.

Este artículo no cita ningún par de apriete, porque el par pertenece al vehículo — el
perno, la rosca, el larguero — y no al soporte. Utilice la información de servicio del
vehículo.

Nada de esto afecta al cumplimiento de emisiones. Un soporte de motor es un soporte y un
buje: no interviene en el recorrido del escape, la dosificación de combustible ni el control
de evaporaciones, y ninguno de los veinticuatro anuncios lleva campo CARB ni Executive Order.
