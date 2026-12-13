// Package shapes drills structs, value vs pointer receivers, and embedding.
package shapes

import (
	"fmt"
	"math"
)

// NOTE: Circle.Area/Perimeter need "math" (math.Pi) and Box.Describe needs
// "fmt". Add those imports yourself when you implement them.

// Rectangle is defined by its width and height.
type Rectangle struct {
	Width  float64
	Height float64
}

// Area returns width * height. Use a VALUE receiver — Area doesn't mutate.
//
// TODO: declare and implement Area — value receiver `r Rectangle`, no params,
// returns float64.

func (r Rectangle) Area() float64 {
	return r.Width * r.Height
}

// Perimeter returns 2 * (width + height).
//
// TODO: declare and implement Perimeter — value receiver `r Rectangle`, no
// params, returns float64.

func (r Rectangle) Perimeter() float64 {
	return 2 * (r.Width + r.Height)
}

// Circle is defined by its radius.
type Circle struct {
	Radius float64
}

// Area returns π r². Use math.Pi.
//
// TODO: declare and implement Area — value receiver `c Circle`, no params,
// returns float64. Note this is a second method named Area: method names only
// have to be unique per receiver type.

func (c Circle) Area() float64 {
	return math.Pi * c.Radius * c.Radius
}

// Perimeter returns the circumference, 2πr.
//
// TODO: declare and implement Perimeter — value receiver `c Circle`, no
// params, returns float64.

func (c Circle) Perimeter() float64 {
	return 2 * math.Pi * c.Radius
}

// Counter accumulates a running total. Its zero value (count 0) is ready to use.
type Counter struct {
	count int
}

// Inc increases the counter by 1. It MUST use a pointer receiver so the change
// is visible to the caller.
//
// TODO: declare and implement Inc — POINTER receiver `c *Counter`, no params,
// no results.

func (c *Counter) Inc() {
	c.count++
}

// Add increases the counter by n (pointer receiver).
//
// TODO: declare and implement Add — pointer receiver `c *Counter`, one int
// param n, no results.

func (c *Counter) Add(n int) {
	c.count += n
}

// Value returns the current count (value receiver is fine — read only).
//
// TODO: declare and implement Value — value receiver `c Counter`, no params,
// returns int.

func (c Counter) Value() int {
	return c.count
}

// Box embeds a Rectangle and adds a Label. Because Rectangle is embedded
// (no field name), its Area/Perimeter methods are promoted to Box.
type Box struct {
	Label string
	Rectangle
}

// Describe returns a string like "crate: 6.00" where the number is the Box's
// area, formatted with two decimals. Demonstrate that b.Area() works via
// promotion — do NOT redeclare Area on Box.
//
// TODO: declare and implement Describe — value receiver `b Box`, no params,
// returns string.

func (b Box) Describe() string {
	return fmt.Sprintf("%s: %.2f", b.Label, b.Area())
}
