// Package banking drills Go's error model: sentinel errors, custom error
// types, wrapping with %w, and errors.Is / errors.As.
package banking

import "errors"

// NOTE: wrapping with %w needs "fmt". Add that import when you get to
// Account.Withdraw.

// ErrInsufficientFunds is a sentinel error callers can compare against with
// errors.Is — even after it has been wrapped with additional context.
var ErrInsufficientFunds = errors.New("banking: insufficient funds")

// ValidationError is a custom error type carrying structured detail about which
// field failed and why. Callers can recover it with errors.As.
type ValidationError struct {
	Field  string
	Reason string
}

// Error makes ValidationError satisfy the error interface. Format it as
// "invalid <Field>: <Reason>", e.g. "invalid amount: must be positive".
//
// TODO: declare and implement Error — POINTER receiver `e *ValidationError`,
// no params, returns string. The pointer receiver is what makes
// *ValidationError (not ValidationError) the error type.

// Account holds a balance in whole cents.
type Account struct {
	Balance int
}

// Withdraw subtracts amount from the balance. Rules:
//
//   - If amount <= 0, return a *ValidationError with Field "amount" and Reason
//     "must be positive". (Return it as an error.)
//   - If amount > Balance, return an error that WRAPS ErrInsufficientFunds with
//     context, e.g. fmt.Errorf("withdraw %d: %w", amount, ErrInsufficientFunds).
//   - Otherwise subtract amount from Balance and return nil.
//
// TODO: declare and implement Withdraw — pointer receiver `a *Account`, one
// int param amount, returns error.

// IsInsufficientFunds reports whether err (or anything it wraps) is
// ErrInsufficientFunds. Use errors.Is.
//
// TODO: declare and implement IsInsufficientFunds — one error param err,
// returns bool.

// FieldInError returns the Field of a *ValidationError found anywhere in err's
// chain, plus true. If there is no ValidationError in the chain, it returns
// "", false. Use errors.As.
//
// TODO: declare and implement FieldInError — one error param err, returns
// (string, bool).
