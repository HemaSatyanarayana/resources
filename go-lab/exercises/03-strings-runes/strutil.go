// Package strutil drills UTF-8, runes vs bytes, and the strings/unicode packages.
package strutil

import "unicode"

// NOTE: these need the "strings" and "unicode" imports. Add them yourself as
// you go — an unused import is a compile error in Go, so add each one only
// when you actually reach for it.

// ReverseString reverses s by rune (Unicode code point), NOT by byte, so that
// multi-byte characters survive intact.
// Example: ReverseString("Hello, 世界") == "界世 ,olleH"
//
// TODO: declare and implement ReverseString — one string param s, returns
// string.

func ReverseString(s string) string {
	var runes []rune
	for _, r := range s {
		runes = append(runes, r)
	}
	var result string
	for i := len(runes) - 1; i >= 0; i-- {
		result += string(runes[i])
	}
	return result
}

// IsPalindrome reports whether s reads the same forwards and backwards,
// ignoring case and any character that is not a letter or digit.
// Example: "A man, a plan, a canal: Panama" is a palindrome.
//
// TODO: declare and implement IsPalindrome — one string param s, returns bool.

func IsPalindrome(s string) bool {
	var runes []rune
	for _, r := range s {
		if unicode.IsLetter(r) || unicode.IsDigit(r) {
			runes = append(runes, unicode.ToLower(r))
		}
	}

	var i, j = 0, len(runes) - 1
	for i < j {
		if runes[i] != runes[j] {
			return false
		}
		i++
		j--
	}
	return true
}

// CountVowels returns the number of ASCII vowels (a, e, i, o, u,
// case-insensitive) in s.
//
// TODO: declare and implement CountVowels — one string param s, returns int.

func CountVowels(s string) int {
	count := 0
	for _, r := range s {
		switch unicode.ToLower(r) {
		case 'a', 'e', 'i', 'o', 'u':
			count++
		}
	}
	return count
}

// TitleCase upper-cases the first rune of each whitespace-separated word and
// lower-cases the rest. Build the result with strings.Builder.
// Example: TitleCase("hello WORLD go") == "Hello World Go"
//
// TODO: declare and implement TitleCase — one string param s, returns string.

func TitleCase(s string) string {
	var result string
	var newWord bool = true

	for _, r := range s {
		if unicode.IsSpace(r) {
			result += string(r)
			newWord = true
		} else {
			if newWord {
				result += string(unicode.ToUpper(r))
				newWord = false
			} else {
				result += string(unicode.ToLower(r))
			}
		}
	}

	return result
}
