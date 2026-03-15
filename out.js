var __name__ = (typeof module !== "undefined" && module && typeof require === "function" && require.main === module) ? "__main__" : undefined;
function __range(start, stop, step) {
  if (stop === undefined) { stop = start; start = 0; }
  step = step === undefined ? 1 : step;
  const result = [];
  if (step > 0) {
    for (let i = start; i < stop; i += step) result.push(i);
  } else {
    for (let i = start; i > stop; i += step) result.push(i);
  }
  return result;
}

var Greeter = function(name) {
  this.__init__.apply(this, arguments);
};
Greeter.prototype.__init__ = function(name) {
  this.name = name;
};
Greeter.prototype.greet = function() {
  return (('Hello, ' + this.name) + '!');
};
function main() {
  var g = new Greeter('World');
  console.log(g.greet());
}
if ((__name__ === '__main__')) {
  main();
}