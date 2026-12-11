// Package fundamentals drills Go's control flow, loops, and multiple returns.
package fundamentals

import (
	"errors"
)

// ErrEmpty is returned by Max when called with no arguments.
var ErrEmpty = errors.New("fundamentals: no values provided")

// FizzBuzz returns a slice of length n where index i (0-based) holds the
// FizzBuzz string for the number i+1:
//   - "Fizz"     if divisible by 3
//   - "Buzz"     if divisible by 5
//   - "FizzBuzz" if divisible by both
//   - the decimal number otherwise (e.g. "7")
//
// TODO: declare and implement FizzBuzz — one int param n, returns []string.

// Max returns the largest of the provided values. If no values are given it
// returns ErrEmpty. Use the variadic signature and a range loop.
//
// TODO: declare and implement Max — variadic int param nums, returns
// (int, error).

// IsPrime reports whether n is a prime number. Numbers < 2 are not prime.
// Aim for an O(sqrt(n)) trial-division loop.
//
// TODO: declare and implement IsPrime — one int param n, returns bool.

// GCD returns the greatest common divisor of a and b using Euclid's algorithm.
// GCD(0, 0) is defined here as 0.
//
// TODO: declare and implement GCD — two int params (use the grouped form
// `a, b int`), returns int.
