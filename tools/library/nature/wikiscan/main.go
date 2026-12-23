// wikiscan core.tsv phrases.txt out_class.tsv out_counts.tsv
// 1) writes title, bytes, bold names and first-sentence predicate of articles about natural/technical things
// 2) counts how often each phrase (normalised, up to 6 words) occurs in all article introductions
package main

import (
	"bufio"
	"bytes"
	"fmt"
	"os"
	"strings"
	"sync"
)

var kw = map[string]bool{}

func init() {
	for _, w := range strings.Fields(`species subspecies genus genera family breed breeds cultivar cultivars variety varieties hybrid mineral minerals rock rocks gemstone gem crystal ore
disease diseases disorder disorders syndrome infection infections cancer tumor tumour condition symptom fracture injury inflammation deficiency medication drug drugs antibiotic antidepressant antipsychotic vaccine hormone enzyme protein vitamin steroid
muscle bone nerve artery vein ligament tendon gland organ membrane tissue joint part
star stars constellation crater craters asteroid minor-planet planet dwarf moon satellite exoplanet galaxy galaxies nebula cluster comet meteorite meteor spacecraft probe rocket launch telescope observatory rover lander astronaut cosmonaut supernova pulsar quasar mare mission shuttle
aircraft airplane helicopter airliner fighter bomber glider trainer biplane monoplane locomotive automobile car cars motorcycle scooter truck bus tractor ship boat submarine yacht sailboat canoe tank vehicle missile
programming language software operating system browser protocol algorithm database application editor format library framework processor microprocessor computer console smartphone camera
chemical compound element acid alloy explosive pigment dye polymer plastic solvent salt oxide gas metal isotope hydrocarbon alkaloid amino sugar
fabric textile garment hat shoe cloth footwear headgear cap dress jacket skirt trousers knot stitch
cheese bread dessert cake soup sauce dish sausage pasta noodle beer cocktail wine grape apple fruit vegetable potato tomato pear pepper pastry pie cookie biscuit salad stew curry sandwich confectionery candy drink beverage liqueur spirit tea coffee snack spice herb bean rice nut pancake dumpling porridge
tool weapon sword knife dagger axe polearm gun rifle pistol revolver shotgun carbine cannon howitzer mortar cartridge
bird fish shark ray snake lizard frog toad salamander newt turtle tortoise crocodile spider scorpion beetle moth butterfly ant bee wasp fly mosquito bug cicada grasshopper cricket dragonfly damselfly snail slug mollusk mollusc clam octopus squid crab lobster shrimp jellyfish coral starfish worm mammal rodent bat monkey primate lemur whale dolphin seal antelope deer cat dog horse pony cattle sheep goat pig chicken duck goose pigeon rabbit dinosaur dinosaurs pterosaur reptile amphibian parrot owl hawk eagle hummingbird finch
tree shrub plant herb flower flowering orchid cactus palm fern moss grass fungus mushroom lichen alga seaweed vine conifer pine oak succulent bamboo rose lily tulip iris rhododendron magnolia
bacterium bacteria virus parasite nematode protist
phobia fear therapy surgery procedure test
dance martial sport game ball unit theorem conjecture paradox law effect equation cloud wind storm hurricane cyclone typhoon earthquake volcano landform`) {
		kw[w] = true
	}
}

func isAl(c byte) bool { return c >= 'a' && c <= 'z' || c >= '0' && c <= '9' }

// fold: lower-case ASCII, common accents removed
var acc = map[rune]byte{'á': 'a', 'à': 'a', 'â': 'a', 'ä': 'a', 'ã': 'a', 'å': 'a', 'ā': 'a', 'é': 'e', 'è': 'e', 'ê': 'e', 'ë': 'e', 'í': 'i', 'ì': 'i', 'î': 'i', 'ï': 'i', 'ó': 'o', 'ò': 'o', 'ô': 'o', 'ö': 'o', 'õ': 'o', 'ō': 'o', 'ú': 'u', 'ù': 'u', 'û': 'u', 'ü': 'u', 'ñ': 'n', 'ç': 'c', 'ø': 'o', 'ý': 'y', 'š': 's', 'ž': 'z', 'č': 'c'}

func fold(dst, s []byte) []byte {
	i := 0
	for i < len(s) {
		c := s[i]
		if c < 0x80 {
			if c >= 'A' && c <= 'Z' {
				c += 32
			}
			dst = append(dst, c)
			i++
			continue
		}
		r, n := decode(s[i:])
		i += n
		if r >= 0xC0 && r <= 0x24F {
			l := r
			if r >= 0xC0 && r <= 0xDE {
				l = r + 32
			}
			if b, ok := acc[l]; ok {
				dst = append(dst, b)
				continue
			}
		}
		if r == 0x2019 {
			dst = append(dst, '\'')
			continue
		}
		dst = append(dst, ' ')
	}
	return dst
}
func decode(b []byte) (rune, int) {
	c := b[0]
	if c >= 0xC0 && c < 0xE0 && len(b) > 1 {
		return rune(c&0x1F)<<6 | rune(b[1]&0x3F), 2
	}
	if c >= 0xE0 && c < 0xF0 && len(b) > 2 {
		return rune(c&0x0F)<<12 | rune(b[1]&0x3F)<<6 | rune(b[2]&0x3F), 3
	}
	if c >= 0xF0 && len(b) > 3 {
		return 0x10000, 4
	}
	return 0xFFFD, 1
}

const prime = 1099511628211

type res struct {
	out    []byte
	counts []int32
}

func main() {
	ph := map[uint64]int32{}
	var names []string
	first := map[uint64]uint8{}
	pf, _ := os.ReadFile(os.Args[2])
	for _, l := range strings.Split(string(pf), "\n") {
		if l == "" {
			continue
		}
		t := strings.Fields(l)
		h := uint64(14695981039346656037)
		for k, w := range t {
			if k > 0 {
				h = (h ^ 32) * prime
			}
			for i := 0; i < len(w); i++ {
				h = (h ^ uint64(w[i])) * prime
			}
			if k == 0 {
				if uint8(len(t)) > first[h] {
					first[h] = uint8(len(t))
				}
			}
		}
		if _, ok := ph[h]; !ok {
			ph[h] = int32(len(names))
			names = append(names, l)
		}
	}
	fmt.Fprintln(os.Stderr, "phrases", len(names))
	f, _ := os.Open(os.Args[1])
	rd := bufio.NewReaderSize(f, 8<<20)
	type job struct{ b []byte }
	jobs := make(chan []byte, 4)
	outf, _ := os.Create(os.Args[3])
	ow := bufio.NewWriterSize(outf, 4<<20)
	var mu sync.Mutex
	total := make([]int64, len(names))
	var wg sync.WaitGroup
	for w := 0; w < 2; w++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			cnt := make([]int32, len(names))
			var out, buf []byte
			seen := make([]int32, 0, 64)
			for b := range jobs {
				out = out[:0]
				for len(b) > 0 {
					j := bytes.IndexByte(b, '\n')
					if j < 0 {
						j = len(b)
					}
					line := b[:j]
					if j < len(b) {
						b = b[j+1:]
					} else {
						b = nil
					}
					p := bytes.SplitN(line, []byte("\t"), 4)
					if len(p) < 4 {
						continue
					}
					intro := p[3]
					// classification
					if len(intro) > 20 {
						head := intro
						if len(head) > 900 {
							head = head[:900]
						}
						classify(&out, p[0], p[1], head)
					}
					// counting
					buf = fold(buf[:0], intro)
					seen = seen[:0]
					n := len(buf)
					i := 0
					for i < n {
						for i < n && !isAl(buf[i]) {
							i++
						}
						if i >= n {
							break
						}
						st := i
						h := uint64(14695981039346656037)
						for i < n && (isAl(buf[i]) || buf[i] == '\'' && i+1 < n && isAl(buf[i+1]) && i > st) {
							if buf[i] != '\'' {
								h = (h ^ uint64(buf[i])) * prime
							}
							i++
						}
						m, ok := first[h]
						if !ok {
							continue
						}
						if id, ok := ph[h]; ok {
							seen = append(seen, id)
						}
						k := i
						for q := uint8(1); q < m; q++ {
							// next token must be separated by a space or hyphen only
							s := k
							for k < n && (buf[k] == ' ' || buf[k] == '-' || buf[k] == '\'') {
								k++
							}
							if k == s || k >= n || !isAl(buf[k]) {
								break
							}
							h = (h ^ 32) * prime
							s2 := k
							for k < n && (isAl(buf[k]) || buf[k] == '\'' && k+1 < n && isAl(buf[k+1]) && k > s2) {
								if buf[k] != '\'' {
									h = (h ^ uint64(buf[k])) * prime
								}
								k++
							}
							if id, ok := ph[h]; ok {
								seen = append(seen, id)
							}
						}
					}
					for _, id := range seen {
						cnt[id]++
					}
				}
				mu.Lock()
				ow.Write(out)
				mu.Unlock()
			}
			mu.Lock()
			for i, c := range cnt {
				total[i] += int64(c)
			}
			mu.Unlock()
		}()
	}
	var carry []byte
	for {
		b := make([]byte, 4<<20)
		n, err := rd.Read(b)
		if n > 0 {
			b = b[:n]
			j := bytes.LastIndexByte(b, '\n')
			if j < 0 {
				carry = append(carry, b...)
			} else {
				chunk := append(append([]byte{}, carry...), b[:j+1]...)
				carry = append(carry[:0], b[j+1:]...)
				jobs <- chunk
			}
		}
		if err != nil {
			break
		}
	}
	if len(carry) > 0 {
		jobs <- carry
	}
	close(jobs)
	wg.Wait()
	ow.Flush()
	cf, _ := os.Create(os.Args[4])
	cw := bufio.NewWriterSize(cf, 1<<20)
	for i, n := range names {
		fmt.Fprintf(cw, "%s\t%d\n", n, total[i])
	}
	cw.Flush()
}

var vb = [][]byte{[]byte(" is "), []byte(" are "), []byte(" was "), []byte(" were ")}

func classify(out *[]byte, title, size, head []byte) {
	// first verb after the bold title
	b0 := bytes.Index(head, []byte("'''"))
	from := 0
	if b0 >= 0 {
		if e := bytes.Index(head[b0+3:], []byte("'''")); e >= 0 {
			from = b0 + 3 + e + 3
		}
	}
	best := -1
	bl := 0
	for _, v := range vb {
		k := bytes.Index(head[from:], v)
		if k >= 0 && (best < 0 || from+k < best) {
			best = from + k
			bl = len(v)
		}
	}
	if best < 0 {
		return
	}
	pred := head[best+bl:]
	if len(pred) > 330 {
		pred = pred[:330]
	}
	// keyword among the first 34 words
	ok := false
	i, nw := 0, 0
	for i < len(pred) && nw < 34 {
		for i < len(pred) && !(pred[i] >= 'a' && pred[i] <= 'z' || pred[i] >= 'A' && pred[i] <= 'Z') {
			i++
		}
		s := i
		for i < len(pred) && (pred[i] >= 'a' && pred[i] <= 'z' || pred[i] >= 'A' && pred[i] <= 'Z') {
			i++
		}
		if i > s {
			nw++
			if kw[string(bytes.ToLower(pred[s:i]))] {
				ok = true
				break
			}
		}
	}
	if !ok {
		return
	}
	// bold names in the first 700 bytes
	var bolds [][]byte
	h := head
	if len(h) > 700 {
		h = h[:700]
	}
	for len(bolds) < 14 {
		a := bytes.Index(h, []byte("'''"))
		if a < 0 {
			break
		}
		h = h[a+3:]
		e := bytes.Index(h, []byte("'''"))
		if e < 0 {
			break
		}
		if e > 1 && e < 60 {
			bolds = append(bolds, bytes.Trim(h[:e], "' "))
		}
		h = h[e+3:]
	}
	o := *out
	o = append(o, title...)
	o = append(o, '\t')
	o = append(o, size...)
	o = append(o, '\t')
	o = append(o, bytes.Join(bolds, []byte(";"))...)
	o = append(o, '\t')
	o = append(o, head[from:best]...)
	o = append(o, '\t')
	o = append(o, pred...)
	o = append(o, '\n')
	*out = o
}
