// Package collections drills Go's slice and map idioms.
package collections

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

// WordCount splits text on whitespace (use strings.Fields) and returns a map
// from each word to the number of times it appears.
//
// TODO: declare and implement WordCount — one string param text, returns
// map[string]int. You'll need to add the "strings" import.

// Chunk splits s into consecutive sub-slices of at most size elements.
// The final chunk may be shorter. If size <= 0, return nil.
// Example: Chunk([1,2,3,4,5], 2) => [[1,2],[3,4],[5]]
//
// TODO: declare and implement Chunk — params (s []int, size int), returns
// [][]int.
