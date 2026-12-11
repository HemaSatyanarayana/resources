// Package strutil drills UTF-8, runes vs bytes, and the strings/unicode packages.
package strutil

// NOTE: these need the "strings" and "unicode" imports. Add them yourself as
// you go — an unused import is a compile error in Go, so add each one only
// when you actually reach for it.

// ReverseString reverses s by rune (Unicode code point), NOT by byte, so that
// multi-byte characters survive intact.
// Example: ReverseString("Hello, 世界") == "界世 ,olleH"
//
// TODO: declare and implement ReverseString — one string param s, returns
// string.

// IsPalindrome reports whether s reads the same forwards and backwards,
// ignoring case and any character that is not a letter or digit.
// Example: "A man, a plan, a canal: Panama" is a palindrome.
//
// TODO: declare and implement IsPalindrome — one string param s, returns bool.

// CountVowels returns the number of ASCII vowels (a, e, i, o, u,
// case-insensitive) in s.
//
// TODO: declare and implement CountVowels — one string param s, returns int.

// TitleCase upper-cases the first rune of each whitespace-separated word and
// lower-cases the rest. Build the result with strings.Builder.
// Example: TitleCase("hello WORLD go") == "Hello World Go"
//
// TODO: declare and implement TitleCase — one string param s, returns string.
