// wikilead: reduces the shared Wikipedia extract core.tsv (title, bytes, sections, intro; CC BY-SA 3.0)
// to persons.tsv and things.tsv: title, bytes, bold names (a|b|c), lead (first ~420 characters without quote marks).
package main

import (
	"bufio"
	"bytes"
	"os"
	"strconv"
	"strings"
)

func hasYear(s string) bool {
	run := 0
	for i := 0; i < len(s); i++ {
		if s[i] >= '0' && s[i] <= '9' {
			run++
			if run >= 3 {
				return true
			}
		} else {
			run = 0
		}
	}
	return false
}
func cut(s string, n int) string {
	if len(s) <= n {
		return s
	}
	for n > 0 && s[n]&0xC0 == 0x80 {
		n--
	}
	return s[:n]
}

func main() {
	in, _ := os.Open(os.Args[1])
	mk := func(p string) *bufio.Writer { f, _ := os.Create(p); return bufio.NewWriterSize(f, 4<<20) }
	wp, wt, ws := mk(os.Args[2]+"/persons.tsv"), mk(os.Args[2]+"/things.tsv"), mk(os.Args[2]+"/sport.tsv")
	kw := []string{"footballer", "football player", "cricketer", "quarterback", "linebacker", "wide receiver", "running back", "cornerback", "defensive ", "offensive ", "tight end", "fullback", "halfback", "placekicker", "punter", "ice hockey", "basketball player", "rugby", "baseball", "safety", "goalkeeper", "midfielder", "football manager", "football coach", "defender", "striker", "hurler", "football"}
	r := bufio.NewReaderSize(in, 8<<20)
	for {
		line, err := r.ReadBytes('\n')
		if len(line) > 10 {
			c := bytes.SplitN(bytes.TrimRight(line, "\n"), []byte("\t"), 4)
			if len(c) == 4 {
				title := string(c[0])
				b, _ := strconv.Atoi(string(c[1]))
				if b >= 900 && !strings.HasPrefix(title, "List of ") && !strings.HasPrefix(title, "Lists of ") && !strings.HasSuffix(title, "(disambiguation)") {
					t := string(c[3])
					if k := strings.Index(t, " ¶ "); k > 60 {
						t = t[:k]
					}
					var bolds []string
					rest := t
					for len(bolds) < 5 {
						x := strings.Index(rest, "'''")
						if x < 0 {
							break
						}
						y := strings.Index(rest[x+3:], "'''")
						if y < 0 {
							break
						}
						s := strings.Trim(rest[x+3:x+3+y], "' ")
						if s != "" && len(s) < 80 {
							bolds = append(bolds, strings.ReplaceAll(s, "|", "/"))
						}
						rest = rest[x+3+y+3:]
					}
					ls := strings.ReplaceAll(strings.ReplaceAll(t, "'''", ""), "''", "")
					ls = cut(ls, 560)
					isP := false
					if a := strings.IndexByte(ls, '('); a >= 0 && a < 170 {
						e := strings.IndexByte(ls[a:], ')')
						if e < 0 {
							e = len(ls) - a
						}
						s := ls[a : a+e]
						// nested parentheses: look a little further
						if z := a + e + 60; z < len(ls) && strings.Count(s, "(") > 1 {
							s = ls[a:z]
						}
						if strings.Contains(s, "born ") || strings.Contains(s, "b. ") || strings.Contains(s, "died ") || strings.Contains(s, "d. ") || (hasYear(s) && strings.ContainsAny(s, "–—-")) {
							isP = true
						}
					}
					if !isP && strings.Contains(ls, "born ") && (strings.Contains(ls, " is a") || strings.Contains(ls, " was a")) {
						isP = true
					}
					w := wt
					g := "?"
					if isP {
						w = wp
						full := string(c[3])
						f := strings.Count(full, " she ") + strings.Count(full, " her ") + strings.Count(full, "She ") + strings.Count(full, "Her ") + 3*strings.Count(full, "actress") + strings.Count(full, "herself")
						m := strings.Count(full, " he ") + strings.Count(full, " his ") + strings.Count(full, "He ") + strings.Count(full, "His ") + strings.Count(full, "himself")
						if f > m && f > 0 {
							g = "F"
						} else if m > 0 {
							g = "M"
						}
						head := cut(ls, 420)
						for _, k := range kw {
							if strings.Contains(head, k) {
								ws.WriteString(title + "\t" + strings.ReplaceAll(strings.ReplaceAll(full, "'''", ""), "''", "") + "\n")
								break
							}
						}
					} else {
						ls = cut(ls, 420)
					}
					w.WriteString(title)
					w.WriteByte('\t')
					w.Write(c[1])
					w.WriteByte('\t')
					if isP {
						w.WriteString(g + "\t")
					}
					w.WriteString(strings.Join(bolds, "|"))
					w.WriteByte('\t')
					w.WriteString(ls)
					w.WriteByte('\n')
				}
			}
		}
		if err != nil {
			break
		}
	}
	wp.Flush()
	wt.Flush()
	ws.Flush()
}
