// Package pipeline drills channels: directional types, closing, ranging,
// fan-in with select, and building composable stages.
package pipeline

import "sync"

// Gen returns a receive-only channel that emits each of nums in order, then
// closes. Do the sending in a goroutine so Gen returns immediately.
//
// TODO: declare and implement Gen — variadic int param nums, returns
// `<-chan int` (receive-only: the arrow before chan).

// Square is a pipeline STAGE: it reads every value from in, emits its square on
// the returned channel, and closes the returned channel when in is drained.
//
// TODO: declare and implement Square — one `<-chan int` param in, returns
// `<-chan int`. Inside, you'll make a bidirectional `chan int` and return it;
// Go converts it to the receive-only type for you.

// Merge fans several input channels into one. It forwards every value from
// every input to the returned channel, and closes it only after ALL inputs are
// drained. Use a sync.WaitGroup to know when to close.
//
// TODO: declare and implement Merge — variadic `<-chan int` param ins (that's
// `ins ...<-chan int`), returns `<-chan int`.

// Collect drains in completely and returns all received values as a slice.
// (This is how a pipeline's final stage is consumed.)
//
// TODO: declare and implement Collect — one `<-chan int` param in, returns
// []int.

// FirstOf returns the first value to arrive on either a or b using select.
// Exactly one receive should happen.
//
// TODO: declare and implement FirstOf — two `<-chan int` params (grouped form
// `a, b <-chan int`), returns int.

// ensure the sync import is referenced by the package even before you implement
// Merge; delete this once you use sync.WaitGroup.
var _ = sync.WaitGroup{}
