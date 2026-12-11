// Package collections drills Go's slice and map idioms.
package collections

import "strings"

// Reverse returns a new slice with the elements of s in reverse order.
// The input slice must not be modified.
func Reverse(s []int) []int {
	var result []int
	for i := len(s) - 1; i >= 0; i-- {
		result = append(result, s[i])

	}
	return result
}

// Dedup returns a new slice containing the elements of s with duplicates
// removed, preserving the order of first appearance. Use a map as a set.
//
// TODO: declare and implement Dedup — one []int param s, returns []int.
func Dedup(s []int) []int {
	seen := make(map[int]bool)
	var result []int

	for _, v := range s {
		if !seen[v] {
			seen[v] = true
			result = append(result, v)
		}
	}

	return result
}

// WordCount splits text on whitespace (use strings.Fields) and returns a map
// from each word to the number of times it appears.
//
// TODO: declare and implement WordCount — one string param text, returns
// map[string]int. You'll need to add the "strings" import.

func WordCount(text string) map[string]int {
	words := strings.Fields(text)
	counts := make(map[string]int)

	for _, word := range words {
		counts[word]++
	}

	return counts
}

// Chunk splits s into consecutive sub-slices of at most size elements.
// The final chunk may be shorter. If size <= 0, return nil.
// Example: Chunk([1,2,3,4,5], 2) => [[1,2],[3,4],[5]]
//
// TODO: declare and implement Chunk — params (s []int, size int), returns
// [][]int.

func Chunk(s []int, size int) [][]int {
	if size <= 0 {
		return nil
	}

	var chunks [][]int
	for i := 0; i < len(s); i += size {
		end := i + size
		if end > len(s) {
			end = len(s)
		}
		chunks = append(chunks, s[i:end])
	}
	return chunks
}
